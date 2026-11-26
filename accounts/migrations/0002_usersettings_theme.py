from django.db import migrations, models


class Migration(migrations.Migration):

    dependencies = [
        ("accounts", "0001_initial"),
    ]

    operations = [
        migrations.AddField(
            model_name="usersettings",
            name="theme",
            field=models.CharField(
                choices=[("black", "Black"), ("light", "Light")],
                default="black",
                max_length=8,
            ),
        ),
    ]
