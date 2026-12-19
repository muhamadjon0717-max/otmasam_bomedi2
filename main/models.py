
from django.db import models
from django.contrib.auth.models import User


class Course(models.Model):
    name = models.CharField(max_length=100)
    description = models.TextField()

    def __str__(self):
        return self.name


class Student(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)

    student_number = models.CharField(
        max_length=20,
        unique=True,
        null=True,
        blank=True,
        default=None
    )

    full_name = models.CharField(
        max_length=150,
        blank=True,
        default=''
    )

    residence = models.CharField(
        max_length=200,
        blank=True,
        default=''
    )

    def __str__(self):
        return self.full_name or self.user.username



class Enrollment(models.Model):
    student = models.ForeignKey(Student, on_delete=models.CASCADE)
    course = models.ForeignKey(Course, on_delete=models.CASCADE)

    def __str__(self):
        return str(self.student) + " - " + self.course.name

