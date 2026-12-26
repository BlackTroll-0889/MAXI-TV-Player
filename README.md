<div align="center">

# 📺 MAXI-TV Player

**Легкий, швидкий та безкомпромісний IPTV-плеєр для Linux**

![Linux](https://shields.io/badge/Platform-Linux-blue)
![Python](https://shields.io/badge/Python-3.10%2B-yellow)
![Engine](https://shields.io/badge/Engine-libmpv-orange)
![License](https://shields.io/badge/License-GPLv3-green)

</div>

---

## 🖼️ Інтерфейс та трансляція у дії

| Головне вікно та каталог каналів | Відтворення потоку у реальному часі |
| :---: | :---: |
| ![Інтерфейс MAXI-TV Player](screenshot.png) | ![Кадр трансляції MAXI-TV](MAXI_TV_1798136617.png) |

---

## ✨ Основні можливості

* **Миттєвий запуск потоків:** підтримка плейлистів у форматах `.m3u` та `.m3u8` (локальні файли та прямі мережеві посилання).
* **Апаратне прискорення:** плавне відтворення HD та 4K каналів із мінімальним навантаженням на процесор (VA-API / VDPAU / NVDEC).
* **Зручна навігація:** швидкий пошук каналів, групування за категоріями та збереження улюблених ефірів.
* **Мінімалізм без телеметрії:** жодної реклами, прихованих трекерів чи зайвих фонових служб.

---

## 🚀 Встановлення та запуск

Програма адаптована під усі популярні сімейства дистрибутивів Linux:

### 1. Встановлення системних залежностей

* **Arch Linux / Manjaro / EndeavourOS:**
  ```bash
  sudo pacman -S --needed python python-pip mpv vlc git
  ```
* **Debian / Ubuntu / Linux Mint:**
  ```bash
  sudo apt update && sudo apt install -y python3 python3-pip libmpv-dev mpv vlc git
  ```
* **Fedora:**
  ```bash
  sudo dnf install -y python3 python3-pip mpv-libs-devel mpv vlc git
  ```

### 2. Клонування та запуск

```bash
git clone https://github.com/BlackTroll-0889/MAXI-TV-Player.git

cd MAXI-TV-Player
chmod +x install.sh && ./install.sh
```

---

## 🧌 Про розробника

<div align="center">

### **Black Troll AI**
*Інструменти приватності, системної безпеки та мультимедіа для Linux*

📧 **Зворотний зв'язок:** `bastionsecc@proton.me`

</div>

---

## 🖤 Екосистема програм від Black Troll AI

* ⚡ **[MAXI Player](https://github.com/BlackTroll-0889/MAXI-Player)** — нативний аудіоплеєр із 10-смуговим еквалайзером, режимом «БАХ-БАХ», 40+ скінами та інтернет-радіо.
* 🛡️ **[Bastion Security Center](https://github.com/BlackTroll-0889/Bastion-Security-Center)** — графічний центр кібербезпеки, аудиту ядра та аналізу логів локальним ШІ Ollama.

## 📦 Готові пакунки (Releases)

Завантажте готовий інсталятор для вашої системи зі сторінки **Releases**:
- **Ubuntu / Debian:** `sudo apt install ./maxi-tv-player_1.0.0_amd64.deb`
- **Fedora / RedHat:** `sudo dnf install ./maxi-tv-player-1.0.0-1.*.x86_64.rpm`
- **Arch Linux / Manjaro:** `sudo pacman -U ./maxi-tv-player-1.0.0-1-any.pkg.tar.zst`
