"""Add pending_action JSON for write confirmations."""

from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [
        ("assistant", "0002_conversation_summary_through_message"),
    ]

    operations = [
        migrations.AddField(
            model_name="conversation",
            name="pending_action",
            field=models.JSONField(
                blank=True,
                default=None,
                help_text="Write tool awaiting user confirmation (Phase 5).",
                null=True,
            ),
        ),
    ]
