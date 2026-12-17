#!/usr/bin/env bash
# Serviço não crítico de demonstração: registra um "heartbeat" no journal a cada 5s.
echo "tp3-heartbeat iniciado (PID $$)"
trap 'echo "tp3-heartbeat recebeu SIGTERM, encerrando (PID $$)"; exit 0' TERM
while true; do
    echo "heartbeat $(date +%T)"
    sleep 5 &
    wait $!
done
