{{- /*
Erzeugt Namen und Labels und prüft die Webgrenzen für das Deployment.
Vorlagen: tablediffgenerator.name, tablediffgenerator.fullname,
          tablediffgenerator.labels, tablediffgenerator.selectorLabels,
          tablediffgenerator.limit.
*/ -}}
{{- define "tablediffgenerator.limit" -}}
{{- $container := index . 0 -}}
{{- $key := index . 1 -}}
{{- $bytesKey := trimSuffix "MiB" $key -}}
{{- if hasKey $container $bytesKey -}}
  {{- $key = $bytesKey -}}
{{- end -}}
{{- $value := index $container $key -}}
{{- $raw := $value | toString -}}
{{- if kindIs "float64" $value -}}
  {{- $raw = toJson $value -}}
{{- end -}}
{{- $number := int64 $raw -}}
{{- if or (not (regexMatch "^[1-9][0-9]*$" $raw)) (ne (toString $number) $raw) -}}
  {{- fail (printf "container.%s muss eine positive ganze Zahl sein." $key) -}}
{{- end -}}
{{- if and (eq $key "maxFiles") (gt $number 998) -}}
  {{- fail "container.maxFiles darf wegen des Multipart-Limits höchstens 998 sein." -}}
{{- end -}}
{{- if hasSuffix "MiB" $key -}}
  {{- if gt $number 8796093022207 -}}
    {{- fail (printf "container.%s ist für die Umrechnung in Bytes zu groß." $key) -}}
  {{- end -}}
  {{- $number = mul $number 1048576 -}}
{{- end -}}
{{- $number | quote -}}
{{- end -}}

{{- define "tablediffgenerator.name" -}}
{{- default .Chart.Name .Values.nameOverride | trunc 63 | trimSuffix "-" -}}
{{- end -}}

{{- define "tablediffgenerator.fullname" -}}
{{- if .Values.fullnameOverride -}}
{{- .Values.fullnameOverride | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- $name := default .Chart.Name .Values.nameOverride -}}
{{- if contains $name .Release.Name -}}
{{- .Release.Name | trunc 63 | trimSuffix "-" -}}
{{- else -}}
{{- printf "%s-%s" .Release.Name $name | trunc 63 | trimSuffix "-" -}}
{{- end -}}
{{- end -}}
{{- end -}}

{{- define "tablediffgenerator.labels" -}}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version | replace "+" "_" }}
app.kubernetes.io/name: {{ include "tablediffgenerator.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
{{- end -}}

{{- define "tablediffgenerator.selectorLabels" -}}
app.kubernetes.io/name: {{ include "tablediffgenerator.name" . }}
app.kubernetes.io/instance: {{ .Release.Name }}
{{- end -}}
