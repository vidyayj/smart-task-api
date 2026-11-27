from rest_framework import serializers
from .models import Task


class StrictBooleanField(serializers.BooleanField):
    def to_internal_value(self, data):
        if data is True or data is False:
            return data
        self.fail('invalid', input=data)


class TaskSerializer(serializers.ModelSerializer):
    completed = StrictBooleanField(required=False)

    class Meta:
        model = Task
        fields = [
            'id',
            'title',
            'description',
            'completed',
            'due_date',
            'priority',
            'recurrence',
            'parent',
            'created_at',
        ]
        read_only_fields = ['id', 'created_at']