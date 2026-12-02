FROM maven:3.9.9-eclipse-temurin-8 AS build

ARG PROJECT=project1
RUN case "$PROJECT" in \
      project1|project2|project3|project4|project5|project6) \
        version=2.3.1; checksum=dc3a97f3d99791d363e4f70a622b84d6e313bd852f6fdbc777d31eab44cbc112ceeaa20f7bf835492fb654f48ae57e9969f93d3b0e6ec92076d1c5e1b40b4696 ;; \
      project7|project8|project9) \
        version=2.3.0; checksum=258683885383480ba01485d6c6f7dc7cfd559c1584d6ceb7a3bbcf484287f7f57272278568f16227be46b4f92591768ba3d164420d87014a136bf66280508b46 ;; \
      *) echo "Invalid PROJECT: $PROJECT" >&2; exit 1 ;; \
    esac \
    && archive="spark-${version}-bin-hadoop2.7.tgz" \
    && curl -fsSL --retry 3 "https://archive.apache.org/dist/spark/spark-${version}/${archive}" -o /tmp/spark.tgz \
    && echo "$checksum  /tmp/spark.tgz" | sha512sum -c - \
    && mkdir -p /opt/spark \
    && tar -xzf /tmp/spark.tgz --strip-components=1 -C /opt/spark \
    && rm /tmp/spark.tgz
WORKDIR /workspace
COPY . .
RUN case "$PROJECT" in \
      project1|project2|project3|project4|project5|project6|project7|project8|project9) ;; \
      *) echo "Invalid PROJECT: $PROJECT" >&2; exit 1 ;; \
    esac \
    && mvn -B -f "$PROJECT/pom.xml" -DskipTests compile \
       org.apache.maven.plugins:maven-dependency-plugin:3.6.1:copy-dependencies \
       -DincludeScope=runtime \
    && jar cf "$PROJECT/target/job.jar" -C "$PROJECT/target/classes" . \
    && mkdir -p "$PROJECT/target/cluster-dependency" \
    && for bundled in /opt/spark/jars/*.jar; do \
         basename "$bundled" | sed -E 's/-[0-9]+([.-].*)?\.jar$//' ; \
       done > /tmp/spark-artifacts \
    && for dependency in "$PROJECT"/target/dependency/*.jar; do \
         name="$(basename "$dependency")"; \
         artifact="$(echo "$name" | sed -E 's/-[0-9]+([.-].*)?\.jar$//')"; \
         case "$name" in lz4-[0-9]*.jar) continue ;; esac; \
         if ! grep -Fxq "$artifact" /tmp/spark-artifacts; then \
           ln -s "../dependency/$name" "$PROJECT/target/cluster-dependency/$name"; \
         fi; \
       done \
    && rm /tmp/spark-artifacts

FROM eclipse-temurin:8-jre
ARG PROJECT=project1
RUN groupadd --gid 10001 spark && useradd --uid 10001 --gid spark --home-dir /app spark
WORKDIR /app
COPY --from=build /opt/spark /opt/spark
COPY --from=build --chown=10001:10001 /workspace/${PROJECT}/ /app/
COPY docker/spark-submit.sh /opt/spark-submit.sh
RUN sed -i 's/\r$//' /opt/spark-submit.sh \
    && mkdir -p /opt/spark/work && chown spark:spark /opt/spark/work
USER spark
ENV SPARK_HOME=/opt/spark
ENV JOB_CLASS=com.jobreadyprogrammer.spark.Application
ENTRYPOINT ["sh", "-c", "exec java -cp 'target/classes:target/dependency/*' \"$JOB_CLASS\" \"$@\"", "--"]
