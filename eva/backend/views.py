from django.shortcuts import render
from django.http import JsonResponse
# Create your views here.


def info(request):
    return JsonResponse({
"autor": ["Sebastián Acuña"],
"asignatura": "Programación Back End",
"proyecto": "Backend-EVA4",
"descripcion": "Resumen del sistema",
"version": "1.0"
})
