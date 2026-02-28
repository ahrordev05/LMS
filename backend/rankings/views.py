from rest_framework import generics
from rest_framework.decorators import api_view
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Ranking
from .serializers import RankingSerializer


class RankingListView(generics.ListAPIView):
    """List rankings with filters."""
    serializer_class = RankingSerializer
    permission_classes = [IsAuthenticated]
    filterset_fields = ["rank_type", "semester", "department"]

    def get_queryset(self):
        return Ranking.objects.select_related(
            "student", "student__student_profile"
        ).all()


@api_view(["GET"])
def my_ranking_view(request):
    """Get the current user's ranking."""
    rankings = Ranking.objects.filter(student=request.user)
    rank_type = request.query_params.get("type", "gpa")
    semester = request.query_params.get("semester", "")

    qs = rankings.filter(rank_type=rank_type)
    if semester:
        qs = qs.filter(semester=semester)

    ranking = qs.first()
    if not ranking:
        return Response({"message": "No ranking data available."}, status=200)

    return Response(RankingSerializer(ranking).data)
