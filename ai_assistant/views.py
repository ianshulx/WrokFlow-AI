import os
import time
from django.db.models import Q
from google import genai
from google.genai.errors import APIError
from rest_framework import status
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from tasks.models import Task


class WorkspaceAIAssistantView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        question = request.data.get("question", "").strip()
        if not question:
            return Response({"error": "Question required hai."}, status=status.HTTP_400_BAD_REQUEST)

        # 1. RETRIEVAL: Sirf logged-in user ke authorized workspaces ke tasks fetch karo
        user = request.user
        tasks = Task.objects.select_related("project", "assigned_to").filter(
            Q(project__workspace__owner=user) | Q(project__workspace__members=user)
        ).distinct()[:30]

        if not tasks:
            return Response({"answer": "Aapke workspaces mein abhi koi tasks nahi hain."})

        # 2. AUGMENTATION: Tasks ko clean context string mein badlo
        context_lines = [
            f"- [{t.status}] {t.title} (Project: {t.project.title}, Priority: {t.priority}, Due: {t.due_date})"
            for t in tasks
        ]
        workspace_context = "\n".join(context_lines)

        prompt = f"""
        You are WorkFlowAI, a smart project management assistant.
        Answer the user's question strictly based on their workspace tasks below.
        Keep the response concise, actionable, and in Hinglish/English as appropriate.

        WORKSPACE TASKS:
        {workspace_context}

        USER QUESTION:
        {question}
        """

        api_key = os.environ.get("GEMINI_API_KEY")
        if not api_key:
            return Response(
                {"error": "GEMINI_API_KEY environment variable set nahi hai."},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

        # 3. GENERATION with Automatic Retry & Fallback Models
        client = genai.Client(api_key=api_key)
        models_to_try = ["gemini-3.5-flash-lite", "gemini-3-flash-preview", "gemini-2.5-pro"]

        for model_name in models_to_try:
            try:
                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                )
                return Response(
                    {
                        "question": question,
                        "model_used": model_name,
                        "tasks_analyzed": len(context_lines),
                        "answer": response.text,
                    },
                    status=status.HTTP_200_OK,
                )
            except APIError as e:
                if e.code == 503:
                    time.sleep(1)  # 1 second wait karke next fallback model try karein
                    continue
                return Response({"error": str(e)}, status=status.HTTP_502_BAD_GATEWAY)

        return Response(
            {"error": "AI servers abhi high demand par hain, kripya 10 seconds baad dobara try karein."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE,
        )