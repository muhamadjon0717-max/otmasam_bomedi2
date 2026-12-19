
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.forms import AuthenticationForm
from django.contrib.auth.decorators import login_required
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST

from .models import Course, Student, Enrollment
from .forms import RegisterForm, AddStudentForm


# Главная страница
def start(request):
    if request.user.is_authenticated:
        return redirect('home')
    return redirect('register')


# Вход
def user_login(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = AuthenticationForm(request, data=request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            login(request, form.get_user())
            messages.success(request, 'Ты успешно вошёл!')
            return redirect('home')

    return render(request, 'login.html', {'form': form})


# Регистрация

def register(request):
    if request.user.is_authenticated:
        return redirect('home')

    form = RegisterForm(request.POST or None)

    if request.method == 'POST':
        if form.is_valid():
            user = form.save()

            student = Student.objects.create(
                user=user,
                full_name=form.cleaned_data['full_name'],
                student_number=form.cleaned_data['student_number'],
                residence=form.cleaned_data['residence']
            )

            course = form.cleaned_data.get('course')

            if course:
                Enrollment.objects.create(
                    student=student,
                    course=course
                )

            login(request, user)

            messages.success(
                request,
                'Регистрация прошла успешно!'
            )

            return redirect('home')

    return render(request, 'register.html', {
        'form': form
    })



# Выход
@login_required
@require_POST
def user_logout(request):
    logout(request)
    return redirect('login')


# Главная страница
@login_required(login_url='login')
def home(request):
    courses = Course.objects.all()

    students = Student.objects.select_related(
        'user'
    ).prefetch_related(
        'enrollment_set__course'
    ).all()

    return render(request, 'home.html', {
        'courses': courses,
        'students': students
    })


# Страница курса
@login_required(login_url='login')
def course_detail(request, id):
    course = get_object_or_404(Course, id=id)

    enrollments = Enrollment.objects.filter(
        course=course
    ).select_related('student__user')

    return render(request, 'course.html', {
        'course': course,
        'enrollments': enrollments
    })


# Запись на курс
@login_required(login_url='login')
@require_POST
def enroll_course(request, id):
    course = get_object_or_404(Course, id=id)

    if request.user.is_staff:
        return redirect('course_detail', id=id)

    student, created = Student.objects.get_or_create(
        user=request.user
    )

    enrollment, created = Enrollment.objects.get_or_create(
        student=student,
        course=course
    )

    if created:
        messages.success(request, 'Ты записался на курс!')
    else:
        messages.info(request, 'Ты уже записан на этот курс.')

    return redirect('home')


# Добавить курс
@staff_member_required
def add_course(request):
    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()

        if name and description:
            Course.objects.create(
                name=name,
                description=description
            )
            messages.success(request, 'Курс добавлен!')
            return redirect('home')

        messages.error(request, 'Заполни все поля!')

    return render(request, 'add_course.html')


# Изменить курс
@staff_member_required
def edit_course(request, id):
    course = get_object_or_404(Course, id=id)

    if request.method == 'POST':
        name = request.POST.get('name', '').strip()
        description = request.POST.get('description', '').strip()

        if name and description:
            course.name = name
            course.description = description
            course.save()

            messages.success(request, 'Курс изменён!')
            return redirect('home')

        messages.error(request, 'Заполни все поля!')

    return render(request, 'edit_course.html', {
        'course': course
    })


# Удалить курс
@staff_member_required
@require_POST
def delete_course(request, id):
    course = get_object_or_404(Course, id=id)
    course.delete()

    messages.success(request, 'Курс удалён!')
    return redirect('home')


# Добавить студента
@staff_member_required
def add_student(request):
    form = AddStudentForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        number = form.cleaned_data['student_number']
        full_name = form.cleaned_data['full_name']
        course = form.cleaned_data['course']
        residence = form.cleaned_data['residence']

        if Student.objects.filter(student_number=number).exists():
            form.add_error(
                'student_number',
                'Такой номер ученика уже существует!'
            )
        elif User.objects.filter(username=number).exists():
            form.add_error(
                'student_number',
                'Такой пользователь уже существует!'
            )
        else:
            user = User.objects.create_user(
                username=number
            )
            user.set_unusable_password()
            user.save()

            student = Student.objects.create(
                user=user,
                student_number=number,
                full_name=full_name,
                residence=residence
            )

            Enrollment.objects.create(
                student=student,
                course=course
            )

            messages.success(request, 'Ученик успешно добавлен!')
            return redirect('home')

    return render(request, 'add_student.html', {
        'form': form
    })


# Изменить студента
@staff_member_required
def edit_student(request, id):
    student = get_object_or_404(Student, id=id)

    if request.method == 'POST':
        full_name = request.POST.get('full_name', '').strip()
        student_number = request.POST.get('student_number', '').strip()
        residence = request.POST.get('residence', '').strip()

        if full_name and student_number and residence:
            if Student.objects.exclude(id=student.id).filter(
                student_number=student_number
            ).exists():
                messages.error(request, 'Такой номер уже используется!')
            elif User.objects.exclude(id=student.user.id).filter(
                username=student_number
            ).exists():
                messages.error(request, 'Такой пользователь уже существует!')
            else:
                student.full_name = full_name
                student.student_number = student_number
                student.residence = residence

                student.user.username = student_number
                student.user.save()
                student.save()

                messages.success(request, 'Данные ученика изменены!')
                return redirect('home')
        else:
            messages.error(request, 'Заполни все поля!')

    return render(request, 'edit_student.html', {
        'student': student
    })


# Удалить студента
@staff_member_required
@require_POST
def delete_student(request, id):
    student = get_object_or_404(Student, id=id)
    student.user.delete()

    messages.success(request, 'Ученик удалён!')
    return redirect('home')
