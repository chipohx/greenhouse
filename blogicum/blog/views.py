import datetime

from django.contrib.auth.mixins import LoginRequiredMixin
from django.shortcuts import get_object_or_404, redirect
from django.views.generic import (
    CreateView, DeleteView, DetailView, ListView, UpdateView
)
from django.urls import reverse
from django.db.models import Q

from .models import Post, Category, Comment, User, Harvest
from .forms import CommentForm, PostForm, ProfileForm, HarvestForm
from .mixins import PostMixin, CommentMixin


OBJECTS_BY_PAGES = 10


class PostListView(ListView):
    """Список графиков работ (главная страница)"""
    model = Post
    queryset = Post.objects.select_related(
        'author', 'category', 'location').filter(
            pub_date__lte=datetime.datetime.now(),
            is_published=True,
            category__is_published=True
    )
    template_name = 'blog/index.html'
    paginate_by = OBJECTS_BY_PAGES


class PostDetailView(DetailView):
    """Детальный просмотр графика работ"""
    model = Post
    template_name = 'blog/detail.html'
    pk_url_kwarg = 'id'

    def get_object(self, queryset=None):
        obj = super(PostDetailView, self).get_object(queryset=queryset)
        # автор (агроном) видит все свои записи
        if obj.author == self.request.user:
            return get_object_or_404(
                Post, id=self.kwargs['id']
            )
        else:
            return get_object_or_404(
                Post.objects.select_related('author', 'category', 'location')
                .filter(
                    pub_date__lte=datetime.datetime.now(),
                    is_published=True,
                    category__is_published=True
                ),
                id=self.kwargs['id']
            )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = CommentForm()
        context['comments'] = (
            self.object.comments.select_related('author')
        )
        return context


class CategoryListView(ListView):
    """Список работ по определенной культуре"""
    model = Post
    paginate_by = OBJECTS_BY_PAGES
    template_name = 'blog/category.html'

    def get_queryset(self):
        category = get_object_or_404(
            Category,
            slug=self.kwargs['category_slug'],
            is_published=True
        )
        return category.posts.filter(
            is_published=True,
            pub_date__lte=datetime.datetime.now()
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['category'] = get_object_or_404(
            Category,
            slug=self.kwargs['category_slug']
        )
        return context


class PostCreateView(PostMixin, CreateView):
    """Создание графика работ (только для агрономов)"""
    form_class = PostForm

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('blog:profile', args=[self.request.user])


class PostUpdateView(PostMixin, UpdateView):
    """Редактирование графика работ (только автор)"""
    form_class = PostForm
    pk_url_kwarg = 'post_id'

    def dispatch(self, request, *args, **kwargs):
        instance = get_object_or_404(Post, id=kwargs['post_id'])
        if instance.author != request.user:
            return redirect('blog:post_detail', id=self.kwargs['post_id'])
        return super().dispatch(request, *args, **kwargs)

    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'id': self.kwargs['post_id']}
        )


class PostDeleteView(PostMixin, DeleteView):
    """Удаление графика работ (только автор)"""
    pk_url_kwarg = 'post_id'

    def dispatch(self, request, *args, **kwargs):
        instance = get_object_or_404(
            Post,
            id=kwargs['post_id']
        )
        if instance.author != request.user:
            return redirect('blog:post_detail', id=self.kwargs['post_id'])
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['form'] = PostForm(instance=self.object)
        return context

    def get_success_url(self):
        return reverse('blog:profile', args=[self.request.user])


class CommentCreateView(LoginRequiredMixin, CreateView):
    """Создание записи о выполненной работе"""
    model = Comment
    template_name = 'blog/comment.html'
    object = None
    form_class = CommentForm
    pk_url_kwarg = 'post_id'

    def dispatch(self, request, *args, **kwargs):
        self.object = get_object_or_404(Post, id=kwargs['post_id'])
        return super().dispatch(request, *args, **kwargs)

    def form_valid(self, form):
        form.instance.author = self.request.user
        post = Post.objects.get(id=self.kwargs['post_id'])
        form.instance.post = post
        # автоматически меняем статус работы на "выполнено"
        if post.status == 'planned':
            post.status = 'completed'
            post.save()
        return super().form_valid(form)

    def get_success_url(self):
        return reverse(
            'blog:post_detail',
            kwargs={'id': self.kwargs['post_id']}
        )


class CommentUpdateView(CommentMixin, UpdateView):
    """Редактирование записи о работе (только автор)"""
    form_class = CommentForm


class CommentDeleteView(CommentMixin, DeleteView):
    """Удаление записи о работе (только автор)"""
    ...


class ProfileListView(ListView):
    """Профиль пользователя с его графиками работ"""
    model = Post
    template_name = 'blog/profile.html'
    paginate_by = OBJECTS_BY_PAGES

    def get_queryset(self):
        return Post.objects.select_related('author').filter(
            author__username=self.kwargs['username']
        )

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['profile'] = get_object_or_404(
            User,
            username=self.kwargs['username']
        )
        return context


class ProfileUpdateView(LoginRequiredMixin, UpdateView):
    """Редактирование профиля"""
    form_class = ProfileForm
    template_name = 'blog/user.html'

    def get_object(self, queryset=None):
        return self.request.user

    def get_success_url(self):
        return reverse('blog:profile', args=[self.request.user])


# Новые views для управления урожаем
class HarvestCreateView(LoginRequiredMixin, CreateView):
    """Регистрация урожая"""
    model = Harvest
    form_class = HarvestForm
    template_name = 'blog/harvest_form.html'

    def form_valid(self, form):
        form.instance.author = self.request.user
        return super().form_valid(form)

    def get_success_url(self):
        return reverse('blog:harvest_list')


class HarvestListView(ListView):
    """Список урожаев"""
    model = Harvest
    template_name = 'blog/harvest_list.html'
    paginate_by = OBJECTS_BY_PAGES
    queryset = Harvest.objects.select_related(
        'location', 'category', 'author'
    ).order_by('-harvest_date')