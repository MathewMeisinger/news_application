from django.shortcuts import render
from django.views.generic import (
    CreateView, ListView, UpdateView,
    DeleteView, DetailView
)
from django.urls import reverse_lazy
from django.contrib.auth.mixins import LoginRequiredMixin
from users.mixins import JournalistRequiredMixin, EditorRequiredMixin
from .models import Newsletter
from .forms import NewsletterForm
from subscriptions.models import NewsletterSubscription


class JournalistNewsletterListView(
    LoginRequiredMixin,
    JournalistRequiredMixin,
    ListView
):
    '''
    List newsletters created by the logged-in journalist.
    '''
    model = Newsletter
    template_name = 'newsletters/journalist_newsletter_list.html'
    context_object_name = 'newsletters'

    def get_queryset(self):
        return Newsletter.objects.filter(author=self.request.user)


class JournalistNewsletterCreateView(
    LoginRequiredMixin,
    CreateView,
    JournalistRequiredMixin,
):
    '''
    Allow a journalist to create a newsletter.
    '''
    model = Newsletter
    form_class = NewsletterForm
    template_name = 'newsletters/newsletter_form.html'
    success_url = reverse_lazy('journalist-newsletters')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        # Assign ownership before saving the many-to-many article relationships.
        self.object = form.save(commit=False)
        self.object.author = self.request.user
        self.object.save()
        form.save_m2m()
        return super().form_valid(form)


class JournalistNewsletterUpdateView(
    LoginRequiredMixin,
    UpdateView,
    JournalistRequiredMixin
):
    '''
    Allow journalists to update newsletters they created.
    '''
    model = Newsletter
    form_class = NewsletterForm
    template_name = 'newsletters/newsletter_form.html'
    success_url = reverse_lazy('journalist-newsletters')

    def get_queryset(self):
        return Newsletter.objects.filter(author=self.request.user)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class JournalistNewsletterDeleteView(
    JournalistRequiredMixin,
    LoginRequiredMixin,
    DeleteView
):
    '''
    Allow journalists to delete their own newsletters.
    '''
    model = Newsletter
    template_name = 'newsletters/newsletter_confirm_delete.html'
    success_url = reverse_lazy('journalist-newsletters')

    def get_queryset(self):
        return Newsletter.objects.filter(author=self.request.user)


class EditorNewsletterListView(
    LoginRequiredMixin,
    EditorRequiredMixin,
    ListView
):
    '''
    List newsletters available to editors for management.
    '''
    model = Newsletter
    template_name = 'newsletters/editor_newsletter_list.html'
    context_object_name = 'newsletters'


class EditorNewsletterCreateView(
    LoginRequiredMixin,
    EditorRequiredMixin,
    CreateView
):
    '''
    Allow editors to create newsletters.
    '''
    model = Newsletter
    form_class = NewsletterForm
    template_name = 'newsletters/newsletter_form.html'
    success_url = reverse_lazy('editor-newsletters')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        # Assign ownership before saving the many-to-many article relationships.
        self.object = form.save(commit=False)
        self.object.author = self.request.user
        self.object.save()
        form.save_m2m()
        return super().form_valid(form)


class EditorNewsletterUpdateView(
    LoginRequiredMixin,
    EditorRequiredMixin,
    UpdateView
):
    '''
    Allow editors to update newsletters.
    '''
    model = Newsletter
    form_class = NewsletterForm
    template_name = 'newsletters/newsletter_form.html'
    success_url = reverse_lazy('editor-newsletters')

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class EditorNewsletterDeleteView(
  LoginRequiredMixin,
  EditorRequiredMixin,
  DeleteView
):
    '''
    Allow editors to delete newsletters.
    '''
    model = Newsletter
    template_name = 'newsletters/newsletter_confirm_delete.html'
    success_url = reverse_lazy('editor-newsletters')

    def get_queryset(self):
        return Newsletter.objects.all()


class ReaderNewsletterListView(
    LoginRequiredMixin,
    ListView
):
    '''
    List newsletters that the reader can browse.
    '''
    model = Newsletter
    template_name = 'newsletters/reader_newsletter_list.html'
    context_object_name = 'newsletters'


class ReaderNewsletterDetailView(
    LoginRequiredMixin,
    DetailView
):
    '''
    Display one newsletter and its approved articles for readers.
    '''
    model = Newsletter
    template_name = 'newsletters/reader_newsletter_detail.html'
    
    def get_context_data(self, **kwargs):
        # Include only approved articles and show subscription status to readers.
        context = super().get_context_data(**kwargs)
        context['articles'] = self.object.articles.filter(approved=True)
        
        if self.request.user.is_authenticated and self.request.user.role == 'reader':
            context['is_subscribed'] = NewsletterSubscription.objects.filter(
                reader=self.request.user,
                newsletter=self.object
            ).exists()
            
        return context
