from workers import Response, WorkerEntrypoint


class Default(WorkerEntrypoint):
    async def fetch(self, request):
        return Response(status=404, headers={"X-Robots-Tag": "noindex"})
