from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Course


class MyUserCreationForm(UserCreationForm):

    full_name = forms.CharField(
        label='Имя и фамилия',
        max_length=150
    )

    student_number = forms.CharField(
        label='Номер ученика',
        max_length=20
    )

    residence = forms.CharField(
        label='Место проживания',
        max_length=200
    )

    course = forms.ModelChoiceField(
        queryset=Course.objects.all(),
        label='Выберите курс',
        required=False,
        empty_label='Пока не выбрал курс'
    )

    def clean_student_number(self):
        number = self.cleaned_data['student_number']

        from .models import Student

        if Student.objects.filter(student_number=number).exists():
            raise forms.ValidationError(
                'Этот номер ученика уже занят!'
            )

        return number

    def clean_password2(self):
        password1 = self.cleaned_data.get('password1')
        password2 = self.cleaned_data.get('password2')

        if password1 and password2 and password1 != password2:
            raise forms.ValidationError('Пароли не совпадают!')

        return password2

    class Meta:
        model = User
        fields = [
            'username',
            'full_name',
            'student_number',
            'residence',
            'course',
            'password1',
            'password2'
        ]


class RegisterForm(MyUserCreationForm):
    pass


class AddStudentForm(forms.Form):

    student_number = forms.CharField(
        label='Номер ученика',
        max_length=20
    )

    full_name = forms.CharField(
        label='Имя и фамилия',
        max_length=150
    )

    course = forms.ModelChoiceField(
        queryset=Course.objects.all(),
        label='Выберите курс'
    )

    residence = forms.CharField(
        label='Место жительства',
        max_length=200
    )