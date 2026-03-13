from .forms import LoginForm, RegisterForm

def auth_forms(request):
    return {
        'log_form': LoginForm(),
        'reg_form': RegisterForm()
    }