# accounts/forms.py
from django import forms
from django.contrib.auth import get_user_model, authenticate
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm

from .models import DocumentType

User = get_user_model()

DATE_INPUT_FORMAT = "%Y-%m-%d"  # формат для HTML5 <input type="date">


class BootstrapFormMixin:
    """
    Примесь, которая добавляет bootstrap-классы к виджетам.
    """

    def _init_bootstrap_widgets(self):
        for field in self.fields.values():
            widget = field.widget
            if isinstance(widget, forms.CheckboxInput):
                css = widget.attrs.get("class", "")
                widget.attrs["class"] = (css + " form-check-input").strip()
            else:
                css = widget.attrs.get("class", "")
                widget.attrs["class"] = (css + " form-control").strip()


class ClientRegisterForm(BootstrapFormMixin, UserCreationForm):
    """
    Регистрация клиента ТОЛЬКО по паспорту РФ и номеру телефона.
    Email и гражданство в форме не спрашиваем.
    Логин для входа скрыт — генерируется автоматически по номеру телефона.
    """

    class Meta:
        model = User
        fields = [
            "last_name",
            "first_name",
            "middle_name",
            "date_of_birth",
            "document_series",
            "document_number",
            "phone",
            "username",  # скрытое поле, нужно для UserCreationForm
        ]
        labels = {
            "last_name": "Фамилия",
            "first_name": "Имя",
            "middle_name": "Отчество",
            "date_of_birth": "Дата рождения",
            "document_series": "Серия паспорта",
            "document_number": "Номер паспорта",
            "phone": "Номер телефона",
            "username": "Логин (скрыто)",
        }
        help_texts = {
            "username": "",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # скрываем username
        self.fields["username"].widget = forms.HiddenInput()
        self.fields["username"].required = False

        # русские подписи для паролей
        self.fields["password1"].label = "Пароль"
        self.fields["password2"].label = "Подтверждение пароля"
        self.fields["password1"].help_text = ""
        self.fields["password2"].help_text = ""

        # фикс для даты рождения: правильный формат для HTML5 date
        if "date_of_birth" in self.fields:
            self.fields["date_of_birth"].widget = forms.DateInput(
                attrs={"type": "date"},
                format=DATE_INPUT_FORMAT,
            )
            self.fields["date_of_birth"].input_formats = [DATE_INPUT_FORMAT]

        self._init_bootstrap_widgets()

    def clean_phone(self):
        phone = self.cleaned_data.get("phone")
        if phone and User.objects.filter(phone=phone).exists():
            raise forms.ValidationError("Пользователь с таким телефоном уже зарегистрирован.")
        return phone

    def clean_username(self):
        """
        Игнорируем ввод пользователя и генерируем username из телефона.
        Нужно, чтобы UserCreationForm мог создать пользователя.
        """
        phone = self.cleaned_data.get("phone") or ""
        digits = "".join(ch for ch in phone if ch.isdigit())
        base_username = f"u{digits}" if digits else "user"

        base_username = base_username[:150]
        username = base_username
        counter = 1

        while User.objects.filter(username=username).exists():
            suffix = f"_{counter}"
            username = (base_username[: 150 - len(suffix)] + suffix)
            counter += 1

        return username

    def save(self, commit=True):
        """
        Устанавливаем тип документа = Паспорт РФ, гражданство = Россия.
        """
        user = super().save(commit=False)

        user.document_type = DocumentType.RUSSIAN_PASSPORT
        user.citizenship = "Россия"

        if commit:
            user.save()
        return user


class ClientProfileForm(BootstrapFormMixin, forms.ModelForm):
    """
    Редактирование профиля клиента.
    Email и гражданство не редактируем.
    """

    class Meta:
        model = User
        fields = [
            "last_name",
            "first_name",
            "middle_name",
            "date_of_birth",
            "document_series",
            "document_number",
            "phone",
        ]
        labels = {
            "last_name": "Фамилия",
            "first_name": "Имя",
            "middle_name": "Отчество",
            "date_of_birth": "Дата рождения",
            "document_series": "Серия паспорта",
            "document_number": "Номер паспорта",
            "phone": "Номер телефона",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

        # такой же фикс, как в регистрации
        if "date_of_birth" in self.fields:
            self.fields["date_of_birth"].widget = forms.DateInput(
                attrs={"type": "date"},
                format=DATE_INPUT_FORMAT,
            )
            self.fields["date_of_birth"].input_formats = [DATE_INPUT_FORMAT]

        self._init_bootstrap_widgets()


class LoginForm(BootstrapFormMixin, AuthenticationForm):
    """
    Вход ТОЛЬКО по номеру телефона + пароль.
    """

    username = forms.CharField(
        label="Номер телефона",
        max_length=32,
    )
    password = forms.CharField(
        label="Пароль",
        strip=False,
        widget=forms.PasswordInput,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._init_bootstrap_widgets()

    def clean(self):
        phone = self.cleaned_data.get("username")
        password = self.cleaned_data.get("password")

        if phone and password:
            normalized = phone.replace(" ", "").replace("-", "")
            user_obj = (
                User.objects.filter(phone=normalized).first()
                or User.objects.filter(phone=phone).first()
            )

            if user_obj is None:
                raise forms.ValidationError(
                    self.error_messages["invalid_login"],
                    code="invalid_login",
                    params={"username": "телефон"},
                )

            self.user_cache = authenticate(
                self.request,
                username=user_obj.username,
                password=password,
            )

            if self.user_cache is None:
                raise forms.ValidationError(
                    self.error_messages["invalid_login"],
                    code="invalid_login",
                    params={"username": "телефон"},
                )

            self.confirm_login_allowed(self.user_cache)

        return self.cleaned_data
