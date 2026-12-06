#!/usr/bin/env bash
set -euo pipefail

head_branch="${1:-${HEAD_BRANCH:-}}"
base_branch="${2:-${BASE_BRANCH:-}}"
head_repository="${3:-${HEAD_REPOSITORY:-}}"
base_repository="${4:-${BASE_REPOSITORY:-}}"

if [[ -z "$head_branch" || -z "$base_branch" ]]; then
  echo "Uso: validate-branch-flow.sh <origem> <destino> [repo-origem] [repo-destino]" >&2
  exit 2
fi

case "$base_branch" in
  community)
    # Contribuicoes publicas podem vir do repositorio oficial ou de forks.
    ;;
  integration)
    if [[ "$head_branch" != "community" || "$head_repository" != "$base_repository" ]]; then
      echo "::error::Pull Requests para 'integration' devem vir de 'community' do repositorio oficial." >&2
      exit 1
    fi
    ;;
  main)
    if [[ "$head_branch" != "integration" || "$head_repository" != "$base_repository" ]]; then
      echo "::error::Pull Requests para 'main' devem vir de 'integration' do repositorio oficial." >&2
      exit 1
    fi
    ;;
  dev)
    if [[ "$head_repository" != "$base_repository" ]]; then
      echo "::error::Pull Requests legados para 'dev' devem vir do repositorio oficial." >&2
      exit 1
    fi
    case "$head_branch" in
      feature/* | fix/* | bugfix/* | chore/* | docs/*)
        ;;
      *)
        echo "::error::Pull Requests para 'dev' devem vir de feature/*, fix/*, bugfix/*, chore/* ou docs/*, nao de '${head_branch}'." >&2
        exit 1
        ;;
    esac
    ;;
  hml)
    if [[ "$head_branch" != "dev" || "$head_repository" != "$base_repository" ]]; then
      echo "::error::Pull Requests legados para 'hml' devem vir de 'dev' do repositorio oficial." >&2
      exit 1
    fi
    ;;
  *)
    echo "::error::Destino nao suportado pela politica de branches: '${base_branch}'." >&2
    exit 1
    ;;
esac

echo "Fluxo estrutural valido: ${head_branch} -> ${base_branch}."
echo "A rastreabilidade completa e validada por validate-branch-governance.py."
