
from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ('main', '0001_initial'),
    ]

    operations = [
        migrations.AddField(
            model_name='student',
            name='full_name',
            field=models.CharField(
                blank=True,
                default='',
                max_length=150
            ),
        ),
        migrations.AddField(
            model_name='student',
            name='residence',
            field=models.CharField(
                blank=True,
                default='',
                max_length=200
            ),
        ),
        migrations.AddField(
            model_name='student',
            name='student_number',
            field=models.CharField(
                max_length=20,
                null=True,
                blank=True,
                unique=True,
                default=None
            ),
        ),
    ]
