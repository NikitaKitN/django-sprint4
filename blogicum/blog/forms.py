from datetime import timedelta

from django import forms
from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import Comment, Post

User = get_user_model()


class ProfileEditForm(forms.ModelForm):
    class Meta:
        model = User
        fields = ('first_name', 'last_name', 'username', 'email')


class PostForm(forms.ModelForm):
    class Meta:
        model = Post
        exclude = ('author',)
        widgets = {
            'pub_date': forms.DateTimeInput(
                attrs={'type': 'datetime-local'},
                format='%Y-%m-%dT%H:%M',
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields['pub_date'].input_formats = [
            '%Y-%m-%dT%H:%M',
            '%Y-%m-%dT%H:%M:%S',
            '%Y-%m-%d %H:%M:%S',
            '%Y-%m-%d %H:%M',
        ]
        if self.instance and self.instance.pk and self.instance.pub_date:
            local_dt = timezone.localtime(self.instance.pub_date)
            self.initial['pub_date'] = local_dt.strftime('%Y-%m-%dT%H:%M')
        elif not self.initial.get('pub_date'):
            self.fields['pub_date'].initial = timezone.localtime(
                timezone.now()
            ).strftime('%Y-%m-%dT%H:%M')

    def clean_pub_date(self):
        pub_date = self.cleaned_data.get('pub_date')
        now = timezone.now()
        if pub_date is None:
            return now

        if timezone.is_naive(pub_date):
            pub_date = timezone.make_aware(
                pub_date, timezone.get_current_timezone()
            )

        if self.instance and self.instance.pk:
            # При редактировании не блокируем уже сохранённую дату в прошлом,
            # если пользователь её не переносил назад относительно оригинала.
            if self.instance.pub_date is not None:
                original = self.instance.pub_date
                if timezone.is_naive(original):
                    original = timezone.make_aware(
                        original, timezone.get_current_timezone()
                    )
                if abs((pub_date - original).total_seconds()) < 60:
                    return original
            return pub_date

        if pub_date < now - timedelta(minutes=1):
            raise forms.ValidationError(
                'Дата и время публикации не могут быть в прошлом.'
            )
        return pub_date


class CommentForm(forms.ModelForm):
    class Meta:
        model = Comment
        fields = ('text',)
