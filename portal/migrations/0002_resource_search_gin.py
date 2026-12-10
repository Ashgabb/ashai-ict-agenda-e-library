from django.contrib.postgres.indexes import GinIndex
from django.contrib.postgres.search import SearchVector
from django.db import migrations


def create_resource_search_index(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    resource_model = apps.get_model("portal", "Resource")
    index = GinIndex(
        SearchVector("title", "subject", "description", config="simple"),
        name="portal_resource_search_gin",
    )
    index.set_name_with_model(resource_model)
    schema_editor.add_index(resource_model, index)


def remove_resource_search_index(apps, schema_editor):
    if schema_editor.connection.vendor != "postgresql":
        return
    resource_model = apps.get_model("portal", "Resource")
    index = GinIndex(
        SearchVector("title", "subject", "description", config="simple"),
        name="portal_resource_search_gin",
    )
    index.set_name_with_model(resource_model)
    schema_editor.remove_index(resource_model, index)


class Migration(migrations.Migration):
    dependencies = [("portal", "0001_initial")]

    operations = [
        migrations.RunPython(create_resource_search_index, remove_resource_search_index),
    ]
