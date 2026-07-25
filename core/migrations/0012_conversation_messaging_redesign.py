# Generated manually for messaging system redesign

from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):

    dependencies = [
        ('core', '0011_course_duration_hours'),
    ]

    operations = [
        # Create Conversation model
        migrations.CreateModel(
            name='Conversation',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('created_at', models.DateTimeField(auto_now_add=True)),
                ('updated_at', models.DateTimeField(auto_now=True)),
                ('request_status', models.CharField(choices=[('pending', 'Pending'), ('accepted', 'Accepted'), ('declined', 'Declined')], default='pending', max_length=20)),
                ('participants', models.ManyToManyField(related_name='conversations', to='core.userprofile')),
                ('requester', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='conversation_requests', to='core.userprofile')),
            ],
            options={
                'ordering': ['-updated_at'],
            },
        ),
        
        # Backup existing messages by renaming the table
        migrations.RunSQL(
            "ALTER TABLE core_message RENAME TO core_message_backup;",
            reverse_sql="ALTER TABLE core_message_backup RENAME TO core_message;"
        ),
        
        # Create new Message model
        migrations.CreateModel(
            name='Message',
            fields=[
                ('id', models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name='ID')),
                ('body', models.TextField()),
                ('sent_at', models.DateTimeField(auto_now_add=True)),
                ('is_read', models.BooleanField(default=False)),
                ('conversation', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='messages', to='core.conversation')),
                ('sender', models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name='sent_messages', to='core.userprofile')),
            ],
            options={
                'ordering': ['sent_at'],
            },
        ),
    ]
