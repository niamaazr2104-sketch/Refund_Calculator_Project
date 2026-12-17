FROM gcc:latest AS build

WORKDIR /app

COPY refund.c .

RUN gcc -static refund.c -o refund

FROM scratch

ARG VERSION=1.1

LABEL version="${VERSION}"

COPY --from=build /app/refund /refund

ENTRYPOINT ["/refund"]
