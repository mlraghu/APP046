FROM maven:3.8.6-eclipse-temurin-8 AS builder
WORKDIR /app
COPY pom.xml .
COPY src ./src
RUN mvn clean package -DskipTests

FROM tomcat:8.5-jdk8-temurin
WORKDIR /usr/local/tomcat
EXPOSE 8080
COPY --from=builder /app/target/migrationex.war /usr/local/tomcat/webapps/ROOT.war