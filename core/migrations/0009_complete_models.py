from django.db import migrations, models
import django.db.models.deletion

class Migration(migrations.Migration):

    dependencies = [
        ('core', '0007_add_notification_type_field'),
    ]

    operations = [
        migrations.CreateModel(
            name='SkillCategory',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=100, unique=True)),
                ('description', models.TextField(blank=True)),
                ('icon', models.CharField(blank=True, help_text='Font Awesome icon class', max_length=50)),
            ],
            options={
                'verbose_name_plural': 'Skill Categories',
            },
        ),
        migrations.CreateModel(
            name='Tag',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('name', models.CharField(max_length=50, unique=True)),
                ('category', models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, to='core.skillcategory')),
            ],
        ),
        migrations.AlterField(
            model_name='barteroffer',
            name='offered_skill',
            field=models.CharField(help_text='What skill or service are you offering?', max_length=255),
        ),
        migrations.AlterField(
            model_name='barteroffer',
            name='requested_skill',
            field=models.CharField(help_text='What skill or service are you looking for?', max_length=255),
        ),
        migrations.AddField(
            model_name='barteroffer',
            name='offered_skill_category',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='offered_barters', to='core.skillcategory'),
        ),
        migrations.AddField(
            model_name='barteroffer',
            name='requested_skill_category',
            field=models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name='requested_barters', to='core.skillcategory'),
        ),
        migrations.AddField(
            model_name='barteroffer',
            name='tags',
            field=models.ManyToManyField(blank=True, to='core.tag'),
        ),
    ]
