import uuid
from django.db import models
from apps.organizations.models import Organization

class KnowledgeSource(models.Model):
    SOURCE_TYPES = (
        ('DOCUMENT', 'Uploaded Document'),
        ('URL', 'Web Resource'),
        ('MANUAL', 'Manual Knowledge Note'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='knowledge_sources')
    name = models.CharField(max_length=255)
    source_type = models.CharField(max_length=50, choices=SOURCE_TYPES, default='DOCUMENT')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.source_type})"


class KnowledgeDocument(models.Model):
    STATUS_CHOICES = (
        ('PENDING', 'Pending Indexing'),
        ('PROCESSING', 'Processing & Chunking'),
        ('INDEXED', 'Indexed & Searchable'),
        ('FAILED', 'Failed'),
    )

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    organization = models.ForeignKey(Organization, on_delete=models.CASCADE, related_name='knowledge_documents')
    source = models.ForeignKey(KnowledgeSource, on_delete=models.SET_NULL, null=True, blank=True, related_name='documents')
    title = models.CharField(max_length=255)
    content = models.TextField(blank=True)
    file_type = models.CharField(max_length=50, default='text/plain')
    file_size = models.IntegerField(default=0)
    status = models.CharField(max_length=50, choices=STATUS_CHOICES, default='PENDING', db_index=True)
    error_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} [{self.status}]"


class DocumentChunk(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    document = models.ForeignKey(KnowledgeDocument, on_delete=models.CASCADE, related_name='chunks')
    chunk_index = models.IntegerField(default=0)
    content = models.TextField()
    embedding_json = models.JSONField(default=list, blank=True)
    metadata = models.JSONField(default=dict, blank=True)

    class Meta:
        ordering = ['chunk_index']

    def __str__(self):
        return f"{self.document.title} - Chunk #{self.chunk_index}"
