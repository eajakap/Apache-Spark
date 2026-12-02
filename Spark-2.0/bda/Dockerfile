FROM maven:3.9.9-eclipse-temurin-8 AS build

WORKDIR /build
COPY pom.xml .
COPY src ./src
RUN mvn -B -DskipTests package dependency:copy-dependencies -DoutputDirectory=target/dependency

FROM eclipse-temurin:8-jre

WORKDIR /app
COPY --from=build /build/target/bda-0.0.1-SNAPSHOT.jar /app/bda.jar
COPY --from=build /build/target/dependency /app/dependency

ENTRYPOINT ["java", "-cp", "/app/bda.jar:/app/dependency/*"]
CMD ["com.v2maestros.spark.bda.apply.CreditCardDefaultersSolution"]
