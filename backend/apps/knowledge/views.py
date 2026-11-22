import math
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from .models import KnowledgeDocument, DocumentChunk, KnowledgeSource
from .serializers import KnowledgeDocumentSerializer, DocumentChunkSerializer

class KnowledgeDocumentViewSet(viewsets.ModelViewSet):
    serializer_class = KnowledgeDocumentSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        org_id = self.request.query_params.get('organization_id')
        qs = KnowledgeDocument.objects.all()
        if org_id:
            qs = qs.filter(organization_id=org_id)
        elif not user.is_superuser:
            qs = qs.filter(organization__memberships__user=user)
        return qs.distinct()

    def perform_create(self, serializer):
        # Auto-associate with user's org if not specified
        user = self.request.user
        org_id = self.request.data.get('organization') or (user.memberships.first().organization.id if user.memberships.exists() else None)
        doc = serializer.save(organization_id=org_id)
        # Automatically process chunks
        self._process_chunks(doc)

    def _process_chunks(self, document):
        document.status = 'PROCESSING'
        document.save(update_fields=['status'])

        # Split content into ~500 char chunks with slight overlap
        text = document.content or ''
        chunk_size = 500
        step = 450
        chunks = []
        for i in range(0, max(len(text), 1), step):
            chunk_text = text[i:i + chunk_size].strip()
            if chunk_text:
                chunks.append(chunk_text)

        if not chunks:
            chunks = [document.title]

        document.chunks.all().delete()
        for idx, chunk_text in enumerate(chunks):
            DocumentChunk.objects.create(
                document=document,
                chunk_index=idx,
                content=chunk_text,
                metadata={'length': len(chunk_text), 'source': document.title}
            )

        document.status = 'INDEXED'
        document.save(update_fields=['status'])

    @action(detail=True, methods=['post'])
    def process(self, request, pk=None):
        doc = self.get_object()
        self._process_chunks(doc)
        return Response(KnowledgeDocumentSerializer(doc).data)

    @action(detail=False, methods=['post'])
    def search(self, request):
        query = request.data.get('query', '').lower().strip()
        org_id = request.data.get('organization_id')
        if not query:
            return Response({'error': 'Search query is required'}, status=status.HTTP_400_BAD_REQUEST)

        chunks_qs = DocumentChunk.objects.select_related('document').all()
        if org_id:
            chunks_qs = chunks_qs.filter(document__organization_id=org_id)

        # Keyword matching & relevance scoring
        scored_results = []
        keywords = query.split()
        for chunk in chunks_qs[:200]:
            chunk_lower = chunk.content.lower()
            score = 0.0
            for kw in keywords:
                if kw in chunk_lower:
                    score += 1.0 + (chunk_lower.count(kw) * 0.2)
            if score > 0:
                scored_results.append({
                    'chunk_id': chunk.id,
                    'document_id': chunk.document.id,
                    'document_title': chunk.document.title,
                    'content': chunk.content,
                    'score': round(score, 3)
                })

        scored_results.sort(key=lambda x: x['score'], reverse=True)
        return Response({
            'query': query,
            'total_matches': len(scored_results),
            'results': scored_results[:10]
        })
