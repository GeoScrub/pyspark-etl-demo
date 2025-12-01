.PHONY: help build up down logs clean

help:
	@echo "PySpark ETL Demo - Available Commands:"
	@echo "  make build    - Build Docker images"
	@echo "  make up       - Start the application"
	@echo "  make down     - Stop the application"
	@echo "  make logs     - View application logs"
	@echo "  make clean    - Stop and remove containers, volumes"
	@echo "  make restart  - Restart the application"

build:
	docker-compose build

up:
	docker-compose up -d
	@echo ""
	@echo "Application started!"
	@echo "  Frontend: http://localhost:5173"
	@echo "  Backend:  http://localhost:8000"
	@echo "  API Docs: http://localhost:8000/docs"
	@echo ""
	@echo "Run 'make logs' to view logs"

down:
	docker-compose down

logs:
	docker-compose logs -f

clean:
	docker-compose down -v
	@echo "Cleaned up containers and volumes"

restart: down up
