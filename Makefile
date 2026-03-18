SHELL := /bin/bash

.PHONY: install run test lint format seed up down logs k8s-apply helm-install terraform-init terraform-plan

install:
	python3.11 -m pip install --upgrade pip
	python3.11 -m pip install -r requirements.txt

run:
	uvicorn app.main:app --host $${APP_HOST:-0.0.0.0} --port $${APP_PORT:-8000} --reload

test:
	pytest

lint:
	ruff check .
	black --check .

format:
	black .
	ruff check . --fix

seed:
	bash scripts/seed_data.sh

up:
	docker compose up -d --build

down:
	docker compose down -v

logs:
	docker compose logs -f app postgres redis prometheus grafana

k8s-apply:
	kubectl apply -f k8s/namespace.yaml
	kubectl apply -f k8s/configmap.yaml
	kubectl apply -f k8s/secret.example.yaml
	kubectl apply -f k8s/deployment.yaml
	kubectl apply -f k8s/service.yaml
	kubectl apply -f k8s/ingress.yaml
	kubectl apply -f k8s/hpa.yaml

helm-install:
	helm upgrade --install careops-platform ./helm/careops-platform --namespace careops --create-namespace

terraform-init:
	terraform -chdir=infra/terraform init

terraform-plan:
	terraform -chdir=infra/terraform plan -var-file=terraform.tfvars.example
