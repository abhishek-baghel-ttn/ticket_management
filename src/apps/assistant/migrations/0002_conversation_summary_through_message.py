"""Watermark for incremental conversation summarization."""

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("assistant", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="conversation",
            name="summary_through_message_id",
            field=models.PositiveIntegerField(
                default=0,
                help_text="Messages with id <= this value are folded into summary.",
            ),
        ),
    ]
