FROM python:3.12-alpine AS builder
WORKDIR /build
COPY app.py .

FROM python:3.12-alpine AS runner

LABEL org.bstu.course="RSIOT"
LABEL org.bstu.student.id="230241"
LABEL org.bstu.variant="27"
LABEL org.bstu.slug="230241-v27"
LABEL org.opencontainers.image.source="https://github.com/coole-c/smartdom-gitops-v27"

RUN addgroup -S appgroup && adduser -S appuser -G appgroup

WORKDIR /app
COPY --from=builder /build/app.py /app/app.py
RUN chown -R appuser:appgroup /app

USER appuser

ENV PYTHONUNBUFFERED=1 \
    PORT=8107 \
    APP_NAME=alerts \
    STU_ID=230241 \
    STU_VARIANT=27

EXPOSE 8107

STOPSIGNAL SIGTERM

CMD ["python", "app.py"]
