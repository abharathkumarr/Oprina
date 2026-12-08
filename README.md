<div align="Center">

# Oprina: Conversational AI Avatar Assistant

(It's the first one of its kind)

</div>

![Oprina Screenshot](docs/images/Homescreen.png)


## Overview

Oprina is a revolutionary voice-powered AI assistant that combines conversational intelligence with interactive avatar technology. Through natural voice commands and real-time avatar interactions, Oprina transforms how you manage your digital life—making email management, calendar scheduling, and productivity tasks as simple as having a conversation with a trusted assistant.

Oprina's comprehensive platform features HeyGen streaming avatars for lifelike interactions, seamless Gmail and Google Calendar integration, intelligent voice processing with speech-to-text and text-to-speech capabilities, Google ADK-powered multi-agent architecture with specialized email and calendar agents, and enterprise-grade user authentication and session management. These technologies work together to create an immersive, voice-first experience that makes AI assistance feel natural and intuitive!


<div align="center">
<table border="0">
<tr>
<td>
<img src="docs/images/adk_logo.png" alt="Google Agent Development Kit" width="300"/>
</td>
<td style="vertical-align: middle; padding-left: 20px;">
<h2><strong>Built for the Agent Development Kit Hackathon with Google Cloud</strong></h2>
</td>
</tr>
</table>
</div>
</div>

***

## See it in action

[Oprina Demo](https://github.com/user-attachments/assets/542a9d0a-b062-4f90-9d13-94cb3d4cf45c)

Go to https://www.oprinaai.com to see Oprina live.

## Table of Contents

- [Oprina Architecture](#oprina-architecture)
  - [Backend API](#backend-api)
  - [Frontend](#frontend)
  - [Oprina Agent](#oprina-agent)
  - [Vertex Deployment](#vertex-deployment)
  - [Supabase Database](#supabase-database)
- [Run Locally / Self-Hosting](#run-locally--self-hosting)
- [Acknowledgements](#acknowledgements)
- [License](#license)

## Oprina Architecture

![Architecture Diagram](docs/images/Oprina_Architecture_Diagram.drawio.png)

Oprina consists of five main components working together to deliver a seamless conversational AI experience:

### Backend API
FastAPI-based service that handles REST endpoints, user authentication, avatar session management, and integration with external services like Google Cloud AI and HeyGen APIs. 📖 [See Backend README](./backend/README.md)

### Frontend
React/TypeScript application providing a responsive web interface with real-time avatar streaming, voice controls, chat interface, user settings, and dashboard functionality. 📖 [See Frontend README](./frontend/README.md)

### Oprina Agent
AI-powered agent system built on Google's Agent Development Kit (ADK) featuring multimodal Gemini 2.5 Flash model, specialized email and calendar sub-agents, voice-optimized conversation flows, and comprehensive tool integration for Gmail and Google Calendar operations.📖 [See Oprina README](./oprina/README.md)

### Vertex Deployment
Google Cloud Vertex AI deployment infrastructure for scalable agent hosting, session management, and production-ready AI model serving with enterprise-grade security and performance. 📖 [See Vertex Deployment README](./vertex-deployment/README.md)

### Supabase Database
PostgreSQL database with real-time capabilities handling user management, conversation history, session state, avatar usage tracking, contact form submissions, and authentication workflows. 📖 [See Supabase README](./supabase/README.md)

## Run Locally / Self-Hosting

Oprina can be self-hosted on your own infrastructure for complete control and privacy. We provide comprehensive guides for different deployment scenarios:

📖 **[Local Development Setup](docs/local-setup.md)** - Complete guide for running Oprina locally with all components

🚀 **[Self-Hosting Guide](docs/self-hosting.md)** - Production deployment instructions for your own servers

Both guides include:
- Prerequisites and requirements
- Step-by-step installation instructions
- Environment configuration
- Troubleshooting tips
- Security considerations

## Acknowledgements

### Contributors

<table>
<tr>

  <td align="center">
        <a href="https://github.com/abharathkumarr">
            <img src="https://github.com/abharathkumarr.png" width="100px;" alt="Bharath Kumar"/>
            <br />
            <sub><b>Bharath Kumar</b></sub>
        </a>
        <br />
        <sub>Developer</sub>
    </td>

  <td align="center">
        <a href="https://github.com/harshitha-se">
            <img src="https://github.com/harshitha-se.png" width="100px;" alt="Harshitha Vadavalli"/>
            <br />
            <sub><b>Harshitha Vadavalli</b></sub>
        </a>
        <br />
        <sub>Developer</sub>
    </td>

  <td align="center">
        <a href="https://github.com/venkatayedupati">
            <img src="https://github.com/venkatayedupati.png" width="100px;" alt="Venkata Siva Sai Krishna Prasad Yedupati"/>
            <br />
            <sub><b>Venkata Siva Sai Krishna Prasad Yedupati</b></sub>
        </a>
        <br />
        <sub>Developer</sub>
    </td>

  <td align="center">
        <sub><b>Daniel Scott</b></sub>
        <br />
        <sub>Developer</sub>
    </td>

</tr>
</table>

### Technologies
- [Google Cloud AI Platform](https://cloud.google.com/ai-platform) - AI model hosting and Vertex AI
- [Google ADK](https://cloud.google.com/agent-development-kit) - Agent development framework
- [HeyGen](https://heygen.com/) - AI avatar generation and streaming
- [Supabase](https://supabase.com/) - Database, authentication, and real-time features
- [React](https://reactjs.org/) - Frontend framework
- [FastAPI](https://fastapi.tiangolo.com/) - Backend API framework

## License

Oprina is licensed under the Apache License, Version 2.0. See [LICENSE](./LICENSE) for the full license text.
