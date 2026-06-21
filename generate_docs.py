import os
from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH

def create_document():
    doc = Document()
    
    title = doc.add_heading('Documentación del Proyecto de Sistemas Distribuidos (DS)', 0)
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    
    doc.add_heading('Integrantes del Equipo', level=1)
    team = [
        "Omar Hernandez Castilo",
        "Iran macias moreno",
        "Alexis Jesus Valdes Diaz",
        "Yehoshua Asaf Troche Alejandro"
    ]
    for member in team:
        doc.add_paragraph(member, style='List Bullet')
        
    doc.add_heading('1. Introducción', level=1)
    p = doc.add_paragraph(
        "Este documento describe la arquitectura, componentes y funcionamiento del proyecto de Sistemas "
        "Distribuidos desarrollado. El proyecto consiste en una plataforma de gestión de recetas de cocina con un "
        "sistema distribuido para el análisis de sentimientos de las reseñas de los usuarios. Se implementa una "
        "arquitectura de microservicios y clientes interactuando a través de API REST."
    )
    
    doc.add_heading('2. Arquitectura del Sistema', level=1)
    p2 = doc.add_paragraph(
        "El sistema sigue un modelo cliente-servidor distribuido en múltiples componentes. Para garantizar la "
        "escalabilidad y el desacoplamiento, las tareas pesadas (como el análisis de sentimientos) se dividen entre "
        "servicios locales y servicios en la nube."
    )
    
    doc.add_heading('3. Componentes Principales', level=1)
    
    doc.add_heading('3.1 Cliente (Frontend Kivy)', level=2)
    doc.add_paragraph(
        "Aplicación de escritorio desarrollada con el framework Kivy (Python). Presenta una interfaz de usuario "
        "moderna (Dark Theme) que permite a los usuarios crear recetas, visualizarlas y dejar reseñas. "
        "Utiliza hilos de ejecución (threading) para hacer peticiones asíncronas a la API sin bloquear la interfaz gráfica."
    )
    
    doc.add_heading('3.2 Servidor Principal (API Gateway - Flask)', level=2)
    doc.add_paragraph(
        "Es el núcleo de comunicación del sistema. Desarrollado en Flask, expone una API RESTFul en el puerto 5000. "
        "Se encarga de gestionar las operaciones CRUD de las recetas y orquestar las llamadas a los microservicios "
        "de análisis de sentimiento cuando un usuario publica una nueva reseña."
    )
    
    doc.add_heading('3.3 Base de Datos (MongoDB)', level=2)
    doc.add_paragraph(
        "Sistema de base de datos NoSQL donde se almacena la información persistente. Las recetas se guardan como "
        "documentos y las reseñas se incrustan (embedded) dentro de cada documento de receta para optimizar las consultas."
    )
    
    doc.add_heading('3.4 Microservicio Local de Sentimientos', level=2)
    doc.add_paragraph(
        "Un servicio independiente desarrollado en Flask que corre en un puerto diferente (5001) simulando un entorno "
        "distribuido. Analiza el texto de las reseñas utilizando un motor basado en reglas y diccionarios de palabras "
        "para clasificar el sentimiento en Positivo, Negativo o Neutral."
    )
    
    doc.add_heading('3.5 Servicio Cloud de IA (Google Gemini)', level=2)
    doc.add_paragraph(
        "Se integra la API de Google Generative AI (Gemini 2.5 Flash) para proporcionar un análisis de sentimientos "
        "avanzado y contextual, determinando el porcentaje de satisfacción del cliente en la nube."
    )
    
    doc.add_heading('4. Flujo de Comunicación (Caso de Uso: Nueva Reseña)', level=1)
    doc.add_paragraph(
        "1. El Cliente Kivy envía un POST request al API Gateway con el texto de la reseña.\n"
        "2. El API Gateway recibe la petición y dispara dos solicitudes:\n"
        "   a) Llama a la API de Google Gemini en la nube.\n"
        "   b) Envía un request HTTP POST al Microservicio Local (puerto 5001).\n"
        "3. El API Gateway espera y consolida ambas respuestas.\n"
        "4. El servidor principal guarda la reseña consolidada en la base de datos MongoDB.\n"
        "5. Se retorna el código de estado HTTP 201 al Cliente Kivy, que procede a actualizar la interfaz."
    )
    
    doc.add_heading('5. Tecnologías Utilizadas', level=1)
    techs = [
        "Python 3",
        "Kivy (GUI Framework)",
        "Flask & Flask-CORS (REST API & Microservicios)",
        "MongoDB & PyMongo (Base de Datos NoSQL)",
        "Google Generative AI (Gemini 2.5 API)",
        "Requests (Manejo de HTTP requests)",
        "Threading (Concurrencia en Cliente)"
    ]
    for tech in techs:
        doc.add_paragraph(tech, style='List Bullet')
        
    doc.save("Documentacion_Proyecto_DS.docx")
    print("Documento guardado con éxito como Documentacion_Proyecto_DS.docx")

if __name__ == '__main__':
    create_document()
