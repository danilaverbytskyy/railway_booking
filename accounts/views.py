# accounts/views.py
from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.mixins import LoginRequiredMixin
from django.contrib.auth.views import LoginView
from django.shortcuts import redirect, render
from django.urls import reverse_lazy
from django.views import View

from .forms import ClientRegisterForm, ClientProfileForm, LoginForm
from .captcha import verify_smartcaptcha


class RegisterView(View):
    """
    Регистрация нового клиента с капчей.
    """

    template_name = "accounts/register.html"
    form_class = ClientRegisterForm

    def get(self, request):
        form = self.form_class()
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        ok, err = verify_smartcaptcha(request)
        form = self.form_class(request.POST)

        if not ok:
            messages.error(request, err)
            return render(request, self.template_name, {"form": form})

        if form.is_valid():
            user = form.save()
            messages.success(request, "Регистрация прошла успешно.")
            # сразу логиним и отправляем на главную
            login(request, user)
            return redirect("search-page")

        return render(request, self.template_name, {"form": form})


class LoginWithCaptchaView(LoginView):
    """
    Авторизация по номеру телефона + пароль + SmartCaptcha.
    После успешного входа перекидывает на главную страницу.
    """

    template_name = "accounts/login.html"
    authentication_form = LoginForm
    # сюда будет редирект после успешного входа
    success_url = reverse_lazy("search-page")

    def post(self, request, *args, **kwargs):
        ok, err = verify_smartcaptcha(request)
        if not ok:
            form = self.get_form()
            messages.error(request, err)
            return self.render_to_response(self.get_context_data(form=form))

        return super().post(request, *args, **kwargs)

    def get_success_url(self):
        """
        На всякий случай переопределяем, чтобы точно всегда
        отправлять пользователя на главную.
        """
        return str(self.success_url)


class ProfileView(LoginRequiredMixin, View):
    """
    Просмотр и редактирование профиля клиента.
    """

    template_name = "accounts/profile.html"
    form_class = ClientProfileForm

    def get(self, request):
        form = self.form_class(instance=request.user)
        return render(request, self.template_name, {"form": form})

    def post(self, request):
        form = self.form_class(request.POST, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, "Профиль успешно обновлён.")
            return redirect("profile")
        return render(request, self.template_name, {"form": form})
