FROM r-base:4.4.1
RUN apt-get update && apt-get install -y --no-install-recommends r-cran-vegan \
 && rm -rf /var/lib/apt/lists/*
WORKDIR /app
COPY data /app/data
