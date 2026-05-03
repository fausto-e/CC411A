# Nist_rng

Generador de bits criptográfico con validación NIST SP 800-22.  
Algoritmo: **ChaCha20** | Tests: #12, #14, #15

Se implementa un generador de bits pseudoaleatorio criptográficamente seguro (CSPRNG) basado en ChaCha20, validado con tres tests del estándar NIST SP 800-22:

- **Test #12** — Approximate Entropy Test
- **Test #14** — Random Excursions Test
- **Test #15** — Random Excursions Variant Test


## Instalación

**Requisitos:** Python 3.8+ y pip.

```bash
# Crear entorno virtual
python -m venv venv

# Activar entorno virtual
source venv/bin/activate        # Linux / macOS
venv\Scripts\activate           # Windows

# Instalar dependencias
pip install -r requirements.txt
```

## Uso

Genera 10,000,000 bits y ejecuta los tres tests NIST:

```bash
python main.py
```
## Ejecución

![](./images/main1.png)
![](./images/main2.png)
