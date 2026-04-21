from django.shortcuts import redirect
from django.urls import reverse_lazy
from django.views.generic import (
    CreateView, ListView, UpdateView,
    DeleteView, DetailView
)
from .models import Article
from django.contrib.auth.mixins import LoginRequiredMixin
from .forms import ArticleCreationForm
from users.mixins import (
    JournalistRequiredMixin,
    EditorRequiredMixin
)
from django.db.models import Q
from publishers.models import Publisher
from subscriptions.models import JournalistSubscription


class ArticleCreateView(
    LoginRequiredMixin,
    JournalistRequiredMixin,
    CreateView
):
    '''
    Create a new article for the logged-in journalist.

    Newly created articles are saved as unapproved so that an editor can review
    them before publication.
    '''
    model = Article
    form_class = ArticleCreationForm
    template_name = 'articles/article_form.html'
    success_url = reverse_lazy('journalist-dashboard')

    def form_valid(self, form):
        # Tie the article to the current journalist.
        form.instance.author = self.request.user
        # New articles must be reviewed by an editor before publication.
        form.instance.approved = False
        return super().form_valid(form)

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class ApprovedArticleListView(ListView):
    '''
    List published articles that are available to readers.
    '''
    model = Article
    template_name = 'articles/reader_article_list.html'
    context_object_name = 'articles'

    def get_queryset(self):
        # Readers should see only articles that have already been approved.
        return Article.objects.filter(approved=True)


class ReaderArticleDetailView(DetailView):
    '''
    Display a single approved article to readers.
    '''
    model = Article
    template_name = 'articles/reader_article_detail.html'
    context_object_name = 'article'

    def get_queryset(self):
        # Prevent direct access to articles that are still awaiting review.
        return Article.objects.filter(approved=True)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)

        # Readers can see whether they are already subscribed to the author.
        if (self.request.user.is_authenticated and
           self.request.user.role == 'reader'):
            context['is_subscribed'] = JournalistSubscription.objects.filter(
                reader=self.request.user,
                journalist=self.object.author
            ).exists()

        return context


class JournalistArticleListView(
    LoginRequiredMixin,
    JournalistRequiredMixin,
    ListView
):
    '''
    List articles written by the logged-in journalist.
    '''
    model = Article
    template_name = 'articles/journalist_article_list.html'
    context_object_name = 'articles'

    def get_queryset(self):
        return Article.objects.filter(author=self.request.user)


class JournalistArticleUpdateView(
    LoginRequiredMixin,
    JournalistRequiredMixin,
    UpdateView
):
    '''
    Allow journalists to edit only their own unapproved articles.
    '''
    model = Article
    form_class = ArticleCreationForm
    template_name = 'articles/article_form.html'
    success_url = reverse_lazy('journalist-articles')

    def get_queryset(self):
        return Article.objects.filter(
            author=self.request.user,
            approved=False
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs


class JournalistDeleteView(
    LoginRequiredMixin,
    JournalistRequiredMixin,
    DeleteView
):
    '''
    Allow journalists to delete only their own unapproved articles.
    '''
    model = Article
    template_name = 'articles/article_confirm_delete.html'
    success_url = reverse_lazy('journalist-articles')

    def get_queryset(self):
        return Article.objects.filter(
            author=self.request.user,
            approved=False
        )


class EditorArticleListView(
    LoginRequiredMixin,
    EditorRequiredMixin,
    ListView
):
    '''
    List articles that an editor is allowed to manage.

    Editors can work with articles assigned to their publishers as well as
    independent articles that do not belong to a publisher.
    '''
    model = Article
    template_name = 'articles/editor_article_list.html'
    context_object_name = 'articles'

    def get_queryset(self):
        publishers = Publisher.objects.filter(editors=self.request.user)
        return Article.objects.filter(
            Q(publisher__in=publishers) |
            Q(publisher__isnull=True)
        )


class EditorArticleDeleteView(
    LoginRequiredMixin,
    EditorRequiredMixin,
    DeleteView
):
    '''
    Allow editors to delete articles within their scope of responsibility.
    '''
    model = Article
    template_name = 'articles/article_confirm_delete.html'
    success_url = reverse_lazy('editor-articles')

    def get_queryset(self):
        publishers = Publisher.objects.filter(editors=self.request.user)
        return Article.objects.filter(
            Q(publisher__in=publishers) |
            Q(publisher__isnull=True)
        )


class EditorArticleReviewView(
    LoginRequiredMixin,
    EditorRequiredMixin,
    UpdateView
):
    '''
    Allow editors to review, edit, and approve submitted articles.
    '''
    model = Article
    form_class = ArticleCreationForm
    template_name = 'articles/editor_article_review.html'
    success_url = reverse_lazy('editor-articles')

    def get_queryset(self):
        publishers = Publisher.objects.filter(editors=self.request.user)
        return Article.objects.filter(
            Q(publisher__in=publishers) |
            Q(publisher__isnull=True)
        )

    def get_form_kwargs(self):
        kwargs = super().get_form_kwargs()
        kwargs['user'] = self.request.user
        return kwargs

    def form_valid(self, form):
        # Save the article and optionally mark it as approved from the review form.
        self.object = form.save(commit=False)

        if 'approved' in self.request.POST:
            self.object.approved = True

        self.object.save()
        form.save_m2m()

        return redirect(self.success_url)
