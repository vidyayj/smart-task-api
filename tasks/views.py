import datetime
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import Task
from .serializers import TaskSerializer
from .errors import error_response, serializer_errors_to_details
from .ai import parse_task_text


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)

        if not serializer.is_valid():
            details = serializer_errors_to_details(serializer.errors)
            return error_response(
                "VALIDATION_ERROR",
                "Validation failed",
                details,
                status.HTTP_400_BAD_REQUEST,
            )

        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    def retrieve(self, request, *args, **kwargs):
        try:
            task = Task.objects.get(pk=kwargs['pk'])
        except (Task.DoesNotExist, ValueError):
            return error_response(
                "NOT_FOUND",
                "Task not found",
                [],
                status.HTTP_404_NOT_FOUND,
            )

        serializer = self.get_serializer(task)
        return Response(serializer.data, status=status.HTTP_200_OK)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop('partial', False)

        try:
            task = Task.objects.get(pk=kwargs['pk'])
        except (Task.DoesNotExist, ValueError):
            return error_response(
                "NOT_FOUND",
                "Task not found",
                [],
                status.HTTP_404_NOT_FOUND,
            )

        serializer = self.get_serializer(task, data=request.data, partial=partial)

        if not serializer.is_valid():
            details = serializer_errors_to_details(serializer.errors)
            return error_response(
                "VALIDATION_ERROR",
                "Validation failed",
                details,
                status.HTTP_400_BAD_REQUEST,
            )

        serializer.save()
        return Response(serializer.data, status=status.HTTP_200_OK)

    def destroy(self, request, *args, **kwargs):
        try:
            task = Task.objects.get(pk=kwargs['pk'])
        except (Task.DoesNotExist, ValueError):
            return error_response(
                "NOT_FOUND",
                "Task not found",
                [],
                status.HTTP_404_NOT_FOUND,
            )

        task.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)

    @action(detail=False, methods=['post'], url_path='from-text')
    def from_text(self, request):
        text = None
        if isinstance(request.data, dict):
            text = request.data.get('text')

        if not isinstance(text, str) or text.strip() == "":
            return error_response(
                "VALIDATION_ERROR",
                "Validation failed",
                [{"field": "text", "issue": "must not be empty"}],
                status.HTTP_400_BAD_REQUEST,
            )

        try:
            parsed = parse_task_text(text, datetime.date.today())
        except Exception:
            return error_response(
                "PARSER_ERROR",
                "Could not parse the text",
                [],
                status.HTTP_502_BAD_GATEWAY,
            )

        serializer = self.get_serializer(data=parsed)
        if not serializer.is_valid():
            details = serializer_errors_to_details(serializer.errors)
            return error_response(
                "PARSER_OUTPUT_INVALID",
                "Parser returned invalid data",
                details,
                status.HTTP_502_BAD_GATEWAY,
            )

        serializer.save()
        return Response(serializer.data, status=status.HTTP_201_CREATED)

    @action(detail=True, methods=['get', 'post'], url_path='subtasks')
    def subtasks(self, request, pk=None):
        try:
            task = Task.objects.get(pk=pk)
        except (Task.DoesNotExist, ValueError):
            return error_response(
                "NOT_FOUND",
                "Task not found",
                [],
                status.HTTP_404_NOT_FOUND,
            )

        if request.method == 'GET':
            children = task.subtasks.all()
            serializer = self.get_serializer(children, many=True)
            return Response(serializer.data, status=status.HTTP_200_OK)

        if task.parent is not None:
            return error_response(
                "INVALID_OPERATION",
                "A subtask cannot have subtasks",
                [],
                status.HTTP_400_BAD_REQUEST,
            )

        serializer = self.get_serializer(data=request.data)
        if not serializer.is_valid():
            details = serializer_errors_to_details(serializer.errors)
            return error_response(
                "VALIDATION_ERROR",
                "Validation failed",
                details,
                status.HTTP_400_BAD_REQUEST,
            )

        serializer.save(parent=task)
        return Response(serializer.data, status=status.HTTP_201_CREATED)