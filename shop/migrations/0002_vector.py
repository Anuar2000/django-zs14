from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [("shop", "0001_initial")]

    operations = [
        migrations.RunSQL("CREATE EXTENSION IF NOT EXISTS vector",  # pgvector: бұлттағы ДҚ-да кеңейтімді қосамыз
                          "DROP EXTENSION IF EXISTS vector"),
    ]
