.PHONY: launch_services launch_with_tests stop_services build_services build_code_runner

launch_services: build_services
	docker compose up

launch_with_api_tests: build_services
	docker compose --profile test up --abort-on-container-exit --exit-code-from app_test

launch_worker_tests: build_services
	docker compose --profile worker_test up --abort-on-container-exit --exit-code-from worker_test

stop_services:
	docker compose down

build_services: build_code_runner
	docker compose build

build_code_runner:
	docker build -t code-runner ./code_processor/src/worker
