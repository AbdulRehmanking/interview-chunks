# Chunk 10 — Docker Containerized Deployment

## Key Docker Commands (Memorize These)

```bash
# Build image
docker build -t my-app .

# Run container
docker run -p 5000:5000 --env-file .env my-app

# Run in background
docker run -d -p 5000:5000 --env-file .env --name my-app my-app

# View running containers
docker ps

# View logs
docker logs my-app -f

# Stop container
docker stop my-app

# Remove container
docker rm my-app

# Remove image
docker rmi my-app

# Shell into running container
docker exec -it my-app /bin/bash
```

## Docker Compose Commands

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f api

# Stop all services
docker-compose down

# Rebuild and restart
docker-compose up -d --build

# Scale a service
docker-compose up -d --scale api=3
```

## Key Concepts to Explain in Interview

| Concept | Explanation |
|---------|-------------|
| Image | Blueprint/template for a container |
| Container | Running instance of an image |
| Volume | Persistent storage that survives container restarts |
| Network | How containers communicate with each other |
| Multi-stage build | Smaller final image by separating build and runtime |
| .dockerignore | Exclude files from image (like .gitignore) |
| HEALTHCHECK | Docker monitors if app is working |
| Non-root user | Security best practice inside container |

## Why Docker?
- Consistent environment (dev = staging = production)
- Easy deployment and scaling
- Isolated dependencies
- Fast rollback to previous version
