from django import forms

from .models import Comment, Post, User, Harvest


class PostForm(forms.ModelForm):
    """Форма для создания/редактирования графика работ"""

    class Meta:
        model = Post
        exclude = ('is_published', 'author', 'status')
        widgets = {
            'pub_date': forms.DateTimeInput(attrs={'type': 'datetime-local'})
        }


class ProfileForm(forms.ModelForm):
    """Форма редактирования профиля пользователя"""

    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')


class CommentForm(forms.ModelForm):
    """Форма для записи о выполненной работе"""

    class Meta:
        model = Comment
        fields = ('text', 'resources_used', 'actual_date')
        widgets = {
            'actual_date': forms.DateTimeInput(attrs={'type': 'datetime-local'})
        }


class HarvestForm(forms.ModelForm):
    """Форма для регистрации урожая"""

    class Meta:
        model = Harvest
        exclude = ('author', 'created_at')
        widgets = {
            'harvest_date': forms.DateInput(attrs={'type': 'date'})
        }
