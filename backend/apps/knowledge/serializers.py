from rest_framework import serializers
from .models import KnowledgeDocument, DocumentChunk, KnowledgeSource

class DocumentChunkSerializer(serializers.ModelSerializer):
    class Meta:
        model = DocumentChunk
        fields = ['id', 'chunk_index', 'content', 'metadata']


class KnowledgeDocumentSerializer(serializers.ModelSerializer):
    chunk_count = serializers.IntegerField(source='chunks.count', read_only=True)

    class Meta:
        model = KnowledgeDocument
        fields = [
            'id', 'organization', 'source', 'title', 'content', 'file_type',
            'file_size', 'status', 'error_message', 'chunk_count',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'created_at', 'updated_at']
