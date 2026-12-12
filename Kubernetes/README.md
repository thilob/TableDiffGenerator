# TableDiffGenerator unter Kubernetes

Diese Anleitung beschreibt den optionalen Kubernetes-Betrieb der Webversion.
Die Windows- und Linux-Desktop-Builds benötigen keinen Cluster. Die Beispiele
beginnen mit Rancher Desktop und verwenden für Rancher Server eine Registry,
die der Cluster erreichen kann.

## Zielbild

Die Anwendung besteht im Kubernetes-Cluster aus:

- einem Docker-Image mit der Flask/Gunicorn-Webanwendung
- optional einem veröffentlichten Image aus GitHub Packages / GHCR
- einem Helm Chart unter `Kubernetes/helm/tablediffgenerator`
- einem `Deployment` für den Pod
- einem `Service` für den Zugriff innerhalb des Clusters
- einem `Ingress` für Zugriff über Hostname in Rancher Desktop

Der Lernpfad ist:

```text
Port-Forward -> NodePort -> Ingress
```

Im Chart ist die Ingress-Variante aus Sicherheitsgründen standardmäßig
deaktiviert. NodePort ist als kommentierte Variante in `values.yaml` erhalten.

## Voraussetzungen

Installiert und gestartet:

- Rancher Desktop mit aktiviertem Kubernetes
- `kubectl`
- `helm`
- Docker-kompatibles Build-Werkzeug

Prüfen:

```bash
kubectl version --client
kubectl cluster-info
helm version
```

Wenn `kubectl cluster-info` keinen Cluster findet, ist Kubernetes in Rancher
Desktop vermutlich noch nicht aktiviert oder der falsche Kubernetes-Kontext
ausgewählt.

Kontext anzeigen:

```bash
kubectl config current-context
kubectl config get-contexts
```

## 1. Image lokal bauen

Im Projektwurzelverzeichnis:

```bash
docker build -f Docker/Dockerfile -t tablediffgenerator-web:local .
```

Falls Rancher Desktop mit `containerd` statt `dockerd/moby` arbeitet, kann der
Build stattdessen so nötig sein:

```bash
nerdctl -n k8s.io build -f Docker/Dockerfile -t tablediffgenerator-web:local .
```

Wichtig ist, dass das Image im Runtime-Speicher des lokalen Kubernetes-Clusters
landet. Das Chart nutzt standardmäßig:

```text
tablediffgenerator-web:local
```

und `imagePullPolicy: IfNotPresent`.

## 1a. Image aus GitHub Packages nutzen

Alternativ zum lokalen Build kann Kubernetes das veröffentlichte Container-Image
aus GitHub Packages ziehen:

```text
ghcr.io/thilob/tablediffgenerator-web:kubernetes-latest
```

Dafür ist eine eigene Values-Datei vorbereitet:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --create-namespace \
  -f Kubernetes/helm/tablediffgenerator/values-ghcr.yaml
```

Das ist vor allem für Rancher Server oder andere Cluster sinnvoll, die nicht auf
deinen lokalen Docker-Image-Speicher zugreifen können.

Die Values-Datei verwendet den fortlaufend aktualisierten Tag
`kubernetes-latest`. Weil dessen `imagePullPolicy` standardmäßig
`IfNotPresent` ist, kann ein neuer Pod das lokal zwischengespeicherte Image
verwenden. Für eine reproduzierbare Installation wähle den Commit-Tag eines
erfolgreichen Builds. Das Beispiel verwendet einen bereits veröffentlichten Tag:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --create-namespace \
  -f Kubernetes/helm/tablediffgenerator/values-ghcr.yaml \
  --set image.tag=kubernetes-49d47595b2f5
```

Soll bewusst `kubernetes-latest` verfolgt werden, muss das Image erneut gezogen
und ein neuer Pod erzeugt werden:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  -f Kubernetes/helm/tablediffgenerator/values-ghcr.yaml \
  --set image.pullPolicy=Always
kubectl -n tablediff rollout restart deployment/tablediffgenerator
kubectl -n tablediff rollout status deployment/tablediffgenerator
```

## 2. Namespace anlegen

```bash
kubectl create namespace tablediff
```

Falls der Namespace schon existiert, ist die Fehlermeldung unkritisch.

## 3. Helm Chart installieren

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff
```

Status prüfen:

```bash
kubectl -n tablediff get pods
kubectl -n tablediff get service
```

Der Pod sollte nach kurzer Zeit `Running` anzeigen.

Details bei Problemen:

```bash
kubectl -n tablediff describe pod -l app.kubernetes.io/name=tablediffgenerator
kubectl -n tablediff logs -l app.kubernetes.io/name=tablediffgenerator
```

## 4. Anwendung öffnen

Die Standardinstallation veröffentlicht die Anwendung nicht nach außen. Für den
ersten Test eignet sich ein direkter Service-Port-Forward:

```bash
kubectl -n tablediff port-forward service/tablediffgenerator 8080:80
```

Danach im Browser öffnen:

```text
http://127.0.0.1:8080
```

Der Health-Check der Anwendung ist hier erreichbar:

```text
http://127.0.0.1:8080/healthz
```

### Optional: Zugriff per Traefik Ingress

Für Rancher Desktop kann der Ingress bewusst aktiviert werden:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --set ingress.enabled=true
```

Danach nutzt die Installation Traefik Ingress:

```text
http://tablediffgenerator.localhost
```

Health-Check:

```text
http://tablediffgenerator.localhost/healthz
```

Prüfen:

```bash
kubectl -n tablediff get ingress
kubectl get ingressclass
```

Wenn Rancher Desktop Traefik nicht direkt auf Port 80 des lokalen Rechners
veröffentlicht, kann der Ingress trotzdem über einen Port-Forward auf Traefik
getestet werden:

```bash
kubectl -n kube-system port-forward service/traefik 18081:80
```

Danach im Browser öffnen:

```text
http://tablediffgenerator.localhost:18081
```

Dieser Weg nutzt weiterhin die Ingress-Regel mit dem Hostnamen
`tablediffgenerator.localhost`; nur der Traefik-Einstieg wird lokal
durchgereicht.

### Optional: Basic-Auth per Secret

Für öffentlich erreichbare Installationen sollte die Webversion mit
Authentifizierung und TLS betrieben werden. Ein Secret für Basic-Auth kann so
angelegt werden:

```bash
kubectl -n tablediff create secret generic tablediff-basic-auth \
  --from-literal=username=tablediff \
  --from-literal=password='ein-langes-passwort'
```

Danach Auth im Chart aktivieren:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --set auth.enabled=true \
  --set auth.existingSecret=tablediff-basic-auth
```

Der Health-Check `/healthz` bleibt ohne Authentifizierung erreichbar.

## 5. Nachverfolgbar: Zugriff per NodePort

NodePort ist ein guter Zwischenschritt vor Ingress. Der Service bekommt dabei
einen festen Port auf dem Kubernetes-Node. Diese Variante ist im Chart nicht
aktiv, aber in `values.yaml` kommentiert dokumentiert.

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --set service.type=NodePort \
  --set service.nodePort=30080 \
  --set ingress.enabled=false
```

Service prüfen:

```bash
kubectl -n tablediff get service tablediffgenerator
```

Danach ist die Anwendung in Rancher Desktop typischerweise hier erreichbar:

```text
http://127.0.0.1:30080
```

Health-Check:

```text
http://127.0.0.1:30080/healthz
```

Zurück zum internen ClusterIP-Service:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --set service.type=ClusterIP \
  --set service.nodePort=null \
  --set ingress.enabled=false
```

Wenn Rancher die Replikazahl über die Oberfläche verändert hat, kann Helm 4
beim Upgrade einen Field-Manager-Konflikt melden, z. B. für `.spec.replicas`.
Dann entweder die gewünschte Replikazahl explizit mitgeben oder erst in Rancher
zurückstellen. Beispiel, wenn aktuell 5 Replikas gewünscht sind:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --set service.type=NodePort \
  --set service.nodePort=30080 \
  --set ingress.enabled=false \
  --set replicaCount=5 \
  --force-conflicts
```

## 6. Aktualisieren nach Codeänderungen

Image neu bauen:

```bash
docker build -f Docker/Dockerfile -t tablediffgenerator-web:local .
```

Deployment neu starten:

```bash
kubectl -n tablediff rollout restart deployment/tablediffgenerator
kubectl -n tablediff rollout status deployment/tablediffgenerator
```

Bei `containerd` entsprechend wieder mit `nerdctl -n k8s.io build ...` bauen.

## 7. Deinstallieren

```bash
helm uninstall tablediffgenerator --namespace tablediff
kubectl delete namespace tablediff
```

## Ingress

Ingress ist im Chart standardmäßig deaktiviert. Rancher Desktop bringt bei
aktivierter Traefik-Option bereits einen passenden Ingress Controller mit. Die
Ingress-Ressource wird ausdrücklich eingeschaltet:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --set ingress.enabled=true
```

Danach:

```text
http://tablediffgenerator.localhost
```

Falls das nicht funktioniert, zuerst prüfen, ob ein Ingress Controller läuft:

```bash
kubectl get ingressclass
kubectl -n ingress-nginx get pods
```

Je nach Rancher-Desktop-Setup kann der Namespace oder die Ingress-Klasse anders
heißen. Für Anfänger ist Port-Forward daher der zuverlässigere erste Weg.

## Rancher Server

Bei einem Rancher-Server-Cluster läuft Kubernetes meistens nicht auf dem lokalen
Rechner. Dann reicht ein lokal gebautes Image nicht aus. Das Image muss in eine
Registry gepusht werden, die der Cluster erreichen kann.

Für dieses Projekt ist GitHub Packages / GHCR als Standard-Registry vorbereitet:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --create-namespace \
  -f Kubernetes/helm/tablediffgenerator/values-ghcr.yaml
```

Das Chart nutzt dann:

```text
ghcr.io/thilob/tablediffgenerator-web:kubernetes-latest
```

Für einen festen Stand wähle auch auf Rancher Server einen veröffentlichten
Commit-Tag:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --create-namespace \
  -f Kubernetes/helm/tablediffgenerator/values-ghcr.yaml \
  --set image.tag=kubernetes-49d47595b2f5
```

Ein Beispiel mit einer eigenen Registry:

```bash
docker build -f Docker/Dockerfile -t registry.example.com/tablediffgenerator-web:1.0.4 .
docker push registry.example.com/tablediffgenerator-web:1.0.4
```

Installation mit diesem Image:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --create-namespace \
  --set image.repository=registry.example.com/tablediffgenerator-web \
  --set image.tag=1.0.4
```

Wenn die Registry privat ist, wird zusätzlich ein `imagePullSecret` benötigt.
Das Chart ist dafür vorbereitet:

```bash
kubectl -n tablediff create secret docker-registry registry-credentials \
  --docker-server=registry.example.com \
  --docker-username=<benutzer> \
  --docker-password=<passwort>

helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --set image.repository=registry.example.com/tablediffgenerator-web \
  --set image.tag=1.0.4 \
  --set 'imagePullSecrets[0].name=registry-credentials'
```

### Interner Rancher-POC mit Traefik

Das Profil `values-rancher-poc.yaml` verwendet den Namespace und Release-Namen
`tablediffgenerator` im folgenden Installationsbeispiel. Die Weboberfläche ist
im internen Netz per HTTP ohne Anmeldung erreichbar. Für vertrauliche Uploads
vorab TLS und Zugriffsschutz einrichten.

**Vor einer Umstellung von Rancher auf Helm** im Projektverzeichnis prüfen:

```bash
kubectl config current-context
kubectl get nodes -L kubernetes.io/hostname
helm list -n tablediffgenerator
kubectl -n tablediffgenerator get deployment,service,ingress
```

Existieren bereits gleichnamige Ressourcen außerhalb von Helm, schlägt die
Erstinstallation wegen des Namenskonflikts fehl. In diesem Fall zuerst die
bestehende Konfiguration sichern und die Umstellung separat planen. Der
folgende Befehl gilt für eine freie Installation oder ein bestehendes
Helm-Release desselben Namens.

```bash
chart=Kubernetes/helm/tablediffgenerator
helm upgrade --install tablediffgenerator "$chart" \
  --namespace tablediffgenerator --create-namespace \
  -f "$chart/values-rancher-poc.yaml" --wait --timeout 5m
kubectl -n tablediffgenerator get pods -o wide
curl -fsS http://tablediff.192.168.213.200.sslip.io/healthz
```

Die zwei Pods laufen bevorzugt auf getrennten Workern. Ist nur einer der
beiden Hosts `wn1` und `wn2` verfügbar, dürfen beide Pods dort laufen.
Pro Pod gelten Limits von 500 mCPU, 512 MiB RAM und 512 MiB für `/tmp`.
Bei jedem Pod-Start prüft Kubernetes das GHCR-Image `kubernetes-latest`.
Ein neues Image unter demselben Tag löst allein keinen Rollout aus.

```bash
kubectl -n tablediffgenerator rollout restart deployment/tablediffgenerator
kubectl -n tablediffgenerator rollout status deployment/tablediffgenerator
```

## Wichtige Chart-Werte

Die wichtigsten Einstellungen stehen in:

```text
Kubernetes/helm/tablediffgenerator/values.yaml
```

Häufige Werte:

- `image.repository`: Name der Container-Image-Repository
- `image.tag`: Image-Version
- `service.type`: standardmäßig `ClusterIP`; `NodePort` ist als kommentierte Variante dokumentiert
- `service.nodePort`: fester NodePort, z. B. `30080`, wenn NodePort explizit aktiviert wird
- `container.maxUploadSize`: maximale Uploadgröße in Bytes
- `container.maxFileSize`: maximale Größe einer einzelnen Datei in Bytes
- `container.maxTablesPerFile`: maximale Tabellenanzahl je Datei
- `container.maxReportChars`: maximale Größe des erzeugten HTML-Berichts in
  Zeichen, standardmäßig `62914560`
- `ingress.enabled`: Ingress ein- oder ausschalten
- `auth.enabled`: optionale Basic-Auth aktivieren, standardmäßig deaktiviert
- `resources`: CPU- und Speichergrenzen
- `tmp.sizeLimit`: Größenlimit für das temporäre Upload-Verzeichnis `/tmp`

Das Chart erlaubt standardmäßig vier HTML-Dateien und die optionale
Parameter-CSV mit jeweils bis zu `72 MiB` (`75497472` Bytes). Für den gesamten
Request einschließlich Multipart-Daten stehen `363 MiB` (`380633088` Bytes)
zur Verfügung. Der Pod hat standardmäßig `512Mi` RAM und ein `768Mi` großes
`/tmp`-Volume für die Uploads und ihre Arbeitskopien. Das Parser-Limit beträgt
`25560` Tabellen pro HTML-Datei. Je Tabelle gelten `150000` Zeilen,
`300000` Zellen und `12288` Zeichen pro Zelle. Stimme bei eigenen Werten oder parallelen
großen Vergleichen die Upload-, Speicher- und Ressourcenlimits aufeinander ab.
Für ein Upgrade eines Releases mit eigenen Limits setze die betreffenden Werte
in der verwendeten Values-Datei oder gib sie explizit mit:

```bash
IMAGE_TAG="kubernetes-$(git rev-parse --short=12 HEAD)"
helm upgrade tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --reuse-values \
  --set-string image.tag="$IMAGE_TAG" \
  --set-string container.maxFileSize=75497472 \
  --set-string container.maxUploadSize=380633088 \
  --set-string container.maxRowsPerTable=150000 \
  --set-string container.maxCellsPerTable=300000 \
  --set-string container.maxCellChars=12288 \
  --set-string container.maxReportChars=62914560 \
  --set-string container.maxTablesPerFile=25560 \
  --set-string tmp.sizeLimit=768Mi
```

Das Beispiel setzt einen erfolgreich gebauten Commit auf `main` und ein Release
mit dem GHCR-Repository als `image.repository` voraus. Ingress und vorgelagerte
Proxys müssen Requests dieser Größe ebenfalls zulassen.

Werte können beim Installieren überschrieben werden:

```bash
helm upgrade --install tablediffgenerator Kubernetes/helm/tablediffgenerator \
  --namespace tablediff \
  --set container.maxUploadSize=33554432 \
  --set container.maxFileSize=8388608 \
  --set container.maxTablesPerFile=1500
```
