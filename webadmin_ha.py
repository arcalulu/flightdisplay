#!/usr/bin/env python3
"""Mode Home Assistant de Flight display : tout ce qui remplace, dans l'application Home Assistant (conteneur gere par le Supervisor),
les fonctions propres au Raspberry Pi (systemd, sudo, mise a jour par git, mot de passe).

Actif seulement si la variable d'environnement FLIGHTDISPLAY_HA vaut 1 (voir homeassistant/Dockerfile). Sur un Raspberry Pi elle n'existe
pas : webadmin importe ce module mais n'en utilise rien.

  - le programme de suivi (main.py) est un processus fils de webadmin, relance s'il s'arrete ;
  - le code est dans l'image (remplace a chaque mise a jour), les donnees dans /data (conservees) ;
  - l'acces passe par l'« ingress » de Home Assistant, qui a deja identifie l'utilisateur.
"""
import collections, json, os, re, shutil, subprocess, sys, threading, time
import urllib.request

HA = os.environ.get("FLIGHTDISPLAY_HA") == "1"
VERSION = os.environ.get("FLIGHTDISPLAY_VERSION", "")
CODE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("FLIGHTDISPLAY_DATA") or "/data/flightdisplay"
PORT = 8099  # port d'ingress (homeassistant/config.yaml) ; il n'est pas publie sur le reseau
INGRESS_IP = "172.30.32.2"  # le Supervisor : la seule adresse autorisee a se connecter (documentation des applications Home Assistant)
TOKEN = os.environ.get("SUPERVISOR_TOKEN", "")

# Reglages sans objet dans Home Assistant : ni ecran physique, ni systemd, ni mise a jour par git, ni mot de passe propre
HIDDEN_CATS = {"server", "paths", "update", "schedule"}
HIDDEN = {("display", "fullscreen"), ("display", "fps"), ("display", "show_trail"), ("label", "scale"), ("panel", "show"),
          ("webscreen", "width"), ("webscreen", "height"), ("webscreen", "alert_when_asleep"),
          ("alert", "sound_on_start"), ("alert", "simulate_on_start"), ("alert", "simulate_seconds"),
          ("alert", "sound"), ("alert", "volume")}  # aucun son : l'alerte est visuelle, et publiee en MQTT pour les automatisations

# Textes de webadmin qui parlent du Raspberry Pi ou de l'ecran branche dessus -> leur version Home Assistant (traduite ensuite comme les autres)
TEXTS = {
    "Raspberry Pi injoignable": "Flight display injoignable",
    "Redémarrage du Pi ou coupure du réseau ? La page se reconnecte toute seule et revient là où vous étiez.":
        "Mise à jour, redémarrage de l'application ou coupure du réseau ? La page se reconnecte toute seule et revient là où vous étiez.",
    "Heure du Pi : {0}": "Heure du serveur : {0}",
    "Afficher la trace des avions sur l'écran web": "Afficher la trace des avions",
    "Même choix pour la page « Écran web », indépendant de l'écran du Pi.": "Trait qui suit le chemin récent de chaque avion.",
    "Taille des étiquettes sur l'écran web": "Taille des étiquettes",
    "Même réglage pour la page « Écran web », indépendant de celui de l'écran (sa résolution peut être très différente).":
        "Agrandit ou réduit toutes les étiquettes à côté des avions, en pourcentage de la taille choisie pour chaque élément (100 % = inchangé).",
    "Afficher le panneau photo sur l'écran web": "Afficher le panneau photo",
    "Décochez pour masquer le panneau photo sur la page « Écran web ». Indépendant de l'écran du Pi.":
        "Décochez pour masquer le panneau photo (et le surlignage de l'avion affiché).",
    "Exporte la configuration du Raspberry Pi dans un fichier, et la restaure (par exemple sur une nouvelle carte SD après une panne).":
        "Exporte la configuration dans un fichier, et la restaure. Pour reprendre celle d'un Raspberry Pi, exportez-la depuis son administration (Réglages, Sauvegarde) puis restaurez-la ici : réglages, clé CARTO et carte suivent.",
    "Adresse du serveur MQTT.": "Adresse du serveur MQTT : core-mosquitto pour l'application Mosquitto broker de Home Assistant.",
    "Test lancé : 10 secondes sur l'écran et l'écran web": "Test lancé : 10 secondes sur le plan",
    "Simule une alerte pendant 10 secondes (son et clignotement) avec l'avion le plus proche du centre, sur l'écran et sur l'écran web, avec un bandeau « Test alerte de proximité ». Les réglages en attente d'enregistrement ne sont pas pris en compte.":
        "Simule une alerte pendant 10 secondes (clignotement) avec l'avion le plus proche du centre, avec un bandeau « Test alerte de proximité ». Les entités MQTT ne changent pas pendant ce test. Les réglages en attente d'enregistrement ne sont pas pris en compte.",
    "Pas d'image : le programme d'affichage est arrêté ou l'écran est en veille.": "Pas d'image : le programme démarre ou est arrêté.",
    "Espace disque du Raspberry Pi et photos de JetPhotos conservées dans le cache. Sans nettoyage automatique, le programme supprime lui-même les photos de plus de 3 jours à son démarrage ; avec le nettoyage automatique, seules les plus anciennes sont supprimées quand le quota est dépassé. Une photo effacée est retéléchargée quand elle est de nouveau nécessaire.":
        "Espace disque de Home Assistant et photos de JetPhotos conservées dans le cache. Sans nettoyage automatique, le programme supprime lui-même les photos de plus de 3 jours à son démarrage ; avec le nettoyage automatique, seules les plus anciennes sont supprimées quand le quota est dépassé. Une photo effacée est retéléchargée quand elle est de nouveau nécessaire.",
    "Nombre d'avions gardés dans la page « Avions vus » : au-delà, les plus anciens sont supprimés. Un historique plus long ralentit la page et pèse sur la carte SD : la valeur par défaut est de 1000 avions, et de 500 sur un Raspberry Pi Zero, mais vous pouvez choisir la valeur que vous voulez. Le changement demande de relancer le programme.":
        "Nombre d'avions gardés dans la page « Avions vus » : au-delà, les plus anciens sont supprimés. Un historique plus long ralentit la page. Le changement demande de relancer le programme.",
    "Au moins 1, sans limite haute. Par défaut 1000 (500 sur un Raspberry Pi Zero). Plus l'historique est long, plus la page « Avions vus » est lente à charger (surtout sur un Raspberry Pi), plus le fichier est gros (environ 360 Ko pour 1000 avions, relu et réécrit par le programme) et plus la carte SD est sollicitée. Les avions les plus anciens sont supprimés quand la limite est dépassée.":
        "Au moins 1, sans limite haute. Par défaut 1000. Plus l'historique est long, plus la page « Avions vus » est lente à charger. Les avions les plus anciens sont supprimés quand la limite est dépassée.",
    "Langue de webadmin (immédiat) et du texte affiché à l'écran par le programme (le programme d'affichage est relancé à l'enregistrement). Pour ajouter une langue, déposez un fichier dans le dossier lang (voir la documentation).":
        "Langue de l'administration (immédiat) et du plan (le programme est relancé à l'enregistrement).",
    "La sauvegarde contient config.ini (réglages, avec ou sans les secrets), la liste des types d'avion, l'état du son et la carte déjà construite (background.png et map_meta.json). Les photos ne sont pas incluses.":
        "La sauvegarde contient config.ini (réglages, avec ou sans les secrets), la liste des types d'avion et la carte déjà construite (background.png et map_meta.json). Les photos ne sont pas incluses.",
    "Détails des avions, état du son, mise à jour.": "Détails des avions, état du programme."
}


def text(s):
    """Version Home Assistant d'un texte de webadmin (le texte lui-meme s'il n'en a pas, ou sur un Raspberry Pi)."""
    return TEXTS.get(s, s) if HA else s


def page(html):
    """Page de webadmin adaptee a Home Assistant : les textes ci-dessus sont remplaces dans le HTML et le JavaScript."""
    for a, b in TEXTS.items():
        for q in ("'", '"'):  # dans une chaine JavaScript, le guillemet qui l'entoure est echappe
            html = html.replace(a.replace(q, "\\" + q), b.replace(q, "\\" + q))
        html = html.replace(a, b)
    return html


def hidden(p):
    return HA and (p["cat"] in HIDDEN_CATS or (p["sec"], p["key"]) in HIDDEN)


# ---------------------------------------------------------------- premier demarrage
def _core(path):
    """Lecture seule de l'API de Home Assistant, par le Supervisor."""
    req = urllib.request.Request("http://supervisor/core/api" + path, headers={"Authorization": "Bearer " + TOKEN})
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.load(r)


def prepare(ini_path):
    """Dossier de donnees : au premier demarrage, configuration d'exemple et carte fournie (comme l'installation automatique du Raspberry Pi),
    dans la langue de Home Assistant. Ensuite, rien n'est touche."""
    os.makedirs(os.path.join(DATA, "cache"), exist_ok=True)
    if not os.path.exists(ini_path):
        with open(os.path.join(CODE, "config.ini.example"), encoding="utf-8-sig") as fh:
            ini = fh.read()
        try:
            lang = str(_core("/config").get("language") or "fr").split("-")[0].lower()
            if lang != "fr":  # une langue sans traduction : l'anglais plutot que le francais
                lang = lang if os.path.exists(os.path.join(CODE, "lang", lang + ".json")) else "en"
                ini = re.sub(r"(?m)^language *=.*$", "language = " + lang, ini, count=1)
        except Exception as e:
            print("Langue de Home Assistant inconnue :", type(e).__name__, flush=True)
        tmp = ini_path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as fh:
            fh.write(ini)
        os.chmod(tmp, 0o600)
        os.replace(tmp, ini_path)
        print("Première configuration créée", flush=True)
    d = os.path.join(CODE, "defaults")
    if not os.path.exists(os.path.join(DATA, "background.png")) or not os.path.exists(os.path.join(DATA, "map_meta.json")):
        for n in ("background.png", "map_meta.json"):
            shutil.copyfile(os.path.join(d, n), os.path.join(DATA, n))
    if not os.path.exists(os.path.join(DATA, "types_extra.txt")):
        shutil.copyfile(os.path.join(d, "types_extra.txt"), os.path.join(DATA, "types_extra.txt"))


# ---------------------------------------------------------------- programme de suivi (remplace le service systemd)
_COORD = re.compile(r"(?<![\w.])-?\d{1,3}\.\d{3,}")
_KEY = re.compile(r"((?:key|token|password)=)[^&\s'\"]+", re.I)


def clean(line):
    """Le journal d'une application est lisible dans Home Assistant et souvent recopie dans un forum : ni position du domicile ni cle."""
    return _KEY.sub(r"\1***", _COORD.sub("***", line))


class Engine:
    """Lance main.py, garde son journal en memoire et le relance s'il s'arrete tout seul."""

    def __init__(self):
        self.lines = collections.deque(maxlen=2000)
        self.mu = threading.RLock()
        self.wake = threading.Event()
        self.want, self.p, self.th = False, None, None

    def log(self, line):
        line = clean(line)
        self.lines.append(time.strftime("%Y-%m-%dT%H:%M:%S ") + line)
        print(line, flush=True)

    def state(self):
        p = self.p
        if p is not None and p.poll() is None:
            return "active"
        return "activating" if self.want else "inactive"

    def start(self):
        with self.mu:
            self.want = True
            self.wake.set()
            if self.th is None:
                self.th = threading.Thread(target=self._loop, daemon=True)
                self.th.start()

    def stop(self):
        with self.mu:
            self.want = False
            p = self.p
        if p is not None and p.poll() is None:
            p.terminate()
            try:
                p.wait(6)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait(3)

    def _loop(self):
        fails = 0
        while True:
            if not self.want:
                self.wake.wait()
            self.wake.clear()
            with self.mu:
                if not self.want:
                    continue
                t0 = time.time()
                try:
                    self.p = p = subprocess.Popen([sys.executable, "-u", os.path.join(CODE, "main.py")], cwd=DATA, stdin=subprocess.DEVNULL,
                                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace")
                except OSError as e:
                    p = None
                    self.log("Erreur : programme de suivi non lancé (%s)" % e)
            if p is not None:
                for line in p.stdout:
                    self.log(line.rstrip())
                rc = p.wait()
                if not self.want:
                    self.log("programme de suivi arrêté")
                    fails = 0
                    continue
                if self.wake.is_set():  # relance demandee pendant l'arret
                    fails = 0
                    continue
                self.log("Erreur : le programme de suivi s'est arrêté (code %s)" % rc)
            fails = 1 if time.time() - t0 > 300 else fails + 1
            self.wake.wait(min(60, 3 * 2 ** min(fails, 5)))

    def action(self, act):
        """start, stop ou restart, avec la meme reponse que les commandes systemctl : (reussi, message)."""
        if act in ("stop", "restart"):
            self.stop()
        if act in ("start", "restart"):
            self.start()
            for _ in range(30):
                if self.state() == "active":
                    break
                time.sleep(0.1)
        return True, ""

    def journal(self, n):
        return "\n".join(list(self.lines)[-n:])


ENGINE = Engine()


# ---------------------------------------------------------------- mises a jour : faites par Home Assistant
class Updater:
    """Meme interface que webadmin_update.Updater, sans rien faire : l'application est mise a jour par Home Assistant."""

    def available(self):
        return False

    can_update = running = available

    def state(self):
        return dict(current=dict(label="v" + VERSION if VERSION else ""), running=False, restarting=False, ok=None, check=None)

    def _no(self, *a):
        raise ValueError("Les mises à jour se font dans Home Assistant : Paramètres, Applications, Flight display.")

    check = start = rollback = _no


# ---------------------------------------------------------------- administration reservee aux administrateurs de Home Assistant
_adm = {"t": 0.0, "ids": frozenset(), "err": ""}
_adm_lock = threading.Lock()
ADMIN_TTL = 300


def _admin_ids():
    """Identifiants des administrateurs actifs (commande config/auth/list de l'API WebSocket de Home Assistant)."""
    import websocket  # paquet websocket-client, present seulement dans l'image Home Assistant
    ws = websocket.create_connection("ws://supervisor/core/websocket", timeout=10)
    try:
        ws.recv()  # auth_required
        ws.send(json.dumps({"type": "auth", "access_token": TOKEN}))
        if json.loads(ws.recv()).get("type") != "auth_ok":
            raise ValueError("connexion refusée")
        ws.send(json.dumps({"id": 1, "type": "config/auth/list"}))
        r = json.loads(ws.recv())
        if not r.get("success"):
            raise ValueError("liste des utilisateurs refusée")
        return frozenset(u["id"] for u in r["result"] if u.get("is_active") and (u.get("is_owner") or "system-admin" in (u.get("group_ids") or ())))
    finally:
        ws.close()


def is_admin(user_id):
    """True si l'utilisateur transmis par l'ingress est administrateur. En cas de doute (Home Assistant ne repond pas) : la derniere liste connue."""
    if not user_id:
        return False
    with _adm_lock:
        age = time.time() - _adm["t"]
        if age > ADMIN_TTL or (user_id not in _adm["ids"] and age > 5):
            _adm["t"] = time.time()
            try:
                _adm["ids"], _adm["err"] = _admin_ids(), ""
            except Exception as e:
                if _adm["err"] != type(e).__name__:
                    print("Vérification des administrateurs impossible :", type(e).__name__, flush=True)
                _adm["err"] = type(e).__name__
        return user_id in _adm["ids"]
