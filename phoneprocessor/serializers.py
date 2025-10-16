from rest_framework import serializers
class FileProcessSerializer(serializers.Serializer):
    file = serializers.FileField()
    column = serializers.CharField(required=False, allow_blank=True, default='phone')
