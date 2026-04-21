from django.shortcuts import render, redirect
from django.urls import reverse_lazy
from django.views.generic import CreateView
from .forms import UserRegistrationForm
from .models import User
from django.contrib.auth.models import Group
from django.views import View
from django.contrib.auth.mixins import LoginRequiredMixin
from django.views.generic import TemplateView
from articles.models import Article


class RegisterView(CreateView):
    '''
    Register a new user and assign them to the matching role group.
    '''
    model = User
    form_class = UserRegistrationForm
    template_name = 'registration/register.html'
    success_url = reverse_lazy('login')

    def form_valid(self, form):
        '''
        Save the user, then add them to the Django group for their role.
        '''
        response = super().form_valid(form)
        role = form.cleaned_data.get('role')

        group = Group.objects.get(name=role.capitalize())
        self.object.groups.add(group)

        return response


class RoleRedirectView(View):
    '''
    Redirect authenticated users to the dashboard for their role.
    '''

    def get(self, request):
        user = request.user

        if not user.is_authenticated:
            return redirect('login')

        if user.role == 'reader':
            return redirect('reader-dashboard')
        elif user.role == 'journalist':
            return redirect('journalist-dashboard')
        elif user.role == 'editor':
            return redirect('editor-dashboard')
        return redirect('login')


class ReaderDashboardView(LoginRequiredMixin, TemplateView):
    '''
    Display the reader dashboard with approved articles.
    '''
    template_name = 'dashboards/reader.html'

    def get_context_data(self, **kwargs):
        # Show readers the pool of published articles available on the platform.
        context = super().get_context_data(**kwargs)
        context['articles'] = Article.objects.filter(
            approved=True
        )
        return context


class EditorDashboardView(LoginRequiredMixin, TemplateView):
    '''
    Display the editor dashboard.
    '''
    template_name = 'dashboards/editor.html'


class JournalistDashboardView(LoginRequiredMixin, TemplateView):
    '''
    Display the journalist dashboard.
    '''
    template_name = 'dashboards/journalist.html'


class EntryPointView(View):
    '''
    Send authenticated users to their dashboard and others to login.
    '''
    def get(self, request):
        if request.user.is_authenticated:
            return redirect('dashboard-redirect')
        return redirect('login')
