#!/usr/bin/env python3
# ============================================================
# MORITZ WEBSITE CLONER PRO v1.0
# CHROME UYUMLU - TÜM DOSYALARI İNDİRİR
# SAHİBE: MORİTZ
# ============================================================

import os
import sys
import time
import requests
import urllib.parse
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
from colorama import Fore, Style, init
import random
import re

init(autoreset=True)

class MoritzCloner:
    def __init__(self):
        self.session = requests.Session()
        self.downloaded = []
        self.failed = []
        self.total_files = 0
        
        # Chrome gibi davran
        self.user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ]
        
        self.headers = {
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
            'Accept-Language': 'tr-TR,tr;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Sec-Fetch-User': '?1',
            'Cache-Control': 'max-age=0',
            'DNT': '1',
            'Sec-GPC': '1',
            'User-Agent': random.choice(self.user_agents)
        }

    def banner(self):
        os.system('clear')
        print(Fore.RED + """
╔════════════════════════════════════════════════════════════════════╗
║                                                                    ║
║     ██╗    ██╗███████╗██████╗ ███████╗██╗████████╗███████╗      ║
║     ██║    ██║██╔════╝██╔══██╗██╔════╝██║╚══██╔══╝██╔════╝      ║
║     ██║ █╗ ██║█████╗  ██████╔╝███████╗██║   ██║   █████╗        ║
║     ██║███╗██║██╔══╝  ██╔══██╗╚════██║██║   ██║   ██╔══╝        ║
║     ╚███╔███╔╝███████╗██████╔╝███████║██║   ██║   ███████╗      ║
║      ╚══╝╚══╝ ╚══════╝╚═════╝ ╚══════╝╚═╝   ╚═╝   ╚══════╝      ║
║                                                                    ║
║              M O R I T Z  W E B S I T E  C L O N E R            ║
║                    SAHİBE: MORİTZ                                ║
║              CHROME UYUMLU - TÜM DOSYALARI İNDİRİR            ║
╚════════════════════════════════════════════════════════════════════╝
        """ + Style.RESET_ALL)
        print(Fore.CYAN + "=" * 70 + Style.RESET_ALL)

    def create_folder(self, folder):
        """Klasör oluştur"""
        if not os.path.exists(folder):
            os.makedirs(folder)
            print(Fore.GREEN + f"[✓] Klasör oluşturuldu: {folder}" + Style.RESET_ALL)

    def get_filename(self, url):
        """Dosya adını al"""
        parsed = urlparse(url)
        filename = os.path.basename(parsed.path)
        if not filename:
            filename = 'index.html'
        return filename

    def get_extension(self, url):
        """Dosya uzantısını al"""
        ext = os.path.splitext(url)[1]
        return ext.lower()

    def download_file(self, url, folder, retry=3):
        """Dosya indir"""
        filename = self.get_filename(url)
        filepath = os.path.join(folder, filename)
        
        if url in self.downloaded:
            return True
        
        for attempt in range(retry):
            try:
                headers = self.headers.copy()
                headers['User-Agent'] = random.choice(self.user_agents)
                
                response = self.session.get(
                    url, 
                    headers=headers,
                    timeout=10,
                    verify=False
                )
                
                if response.status_code == 200:
                    with open(filepath, 'wb') as f:
                        f.write(response.content)
                    self.downloaded.append(url)
                    self.total_files += 1
                    print(Fore.GREEN + f"   [✓] {filename}" + Style.RESET_ALL)
                    return True
                else:
                    print(Fore.YELLOW + f"   [⚠] {filename} ({response.status_code})" + Style.RESET_ALL)
                    return False
                    
            except Exception as e:
                print(Fore.RED + f"   [✗] {filename} (Deneme {attempt+1})" + Style.RESET_ALL)
                time.sleep(1)
        
        self.failed.append(url)
        return False

    def download_page(self, url, folder):
        """Sayfayı indir ve içindeki kaynakları bul"""
        try:
            headers = self.headers.copy()
            headers['User-Agent'] = random.choice(self.user_agents)
            
            response = self.session.get(
                url,
                headers=headers,
                timeout=15,
                verify=False
            )
            
            if response.status_code != 200:
                print(Fore.RED + f"[✗] Sayfa indirilemedi: {url}" + Style.RESET_ALL)
                return None
            
            self.create_folder(folder)
            
            # HTML dosyasını kaydet
            filename = self.get_filename(url)
            if not filename:
                filename = 'index.html'
            filepath = os.path.join(folder, filename)
            
            with open(filepath, 'wb') as f:
                f.write(response.content)
            
            self.downloaded.append(url)
            self.total_files += 1
            print(Fore.GREEN + f"[✓] Sayfa indirildi: {filename}" + Style.RESET_ALL)
            
            # Kaynakları bul
            soup = BeautifulSoup(response.text, 'html.parser')
            base_url = url
            
            # CSS dosyaları
            for link in soup.find_all('link'):
                if link.get('rel') == ['stylesheet']:
                    href = link.get('href')
                    if href:
                        css_url = urljoin(base_url, href)
                        self.download_file(css_url, folder)
            
            # JavaScript dosyaları
            for script in soup.find_all('script'):
                src = script.get('src')
                if src:
                    js_url = urljoin(base_url, src)
                    self.download_file(js_url, folder)
            
            # Resimler
            for img in soup.find_all('img'):
                src = img.get('src')
                if src:
                    img_url = urljoin(base_url, src)
                    self.download_file(img_url, folder)
            
            # Favicon
            for link in soup.find_all('link'):
                if link.get('rel') == ['icon'] or link.get('rel') == ['shortcut icon']:
                    href = link.get('href')
                    if href:
                        icon_url = urljoin(base_url, href)
                        self.download_file(icon_url, folder)
            
            return response.text
            
        except Exception as e:
            print(Fore.RED + f"[✗] Hata: {e}" + Style.RESET_ALL)
            return None

    def clone_site(self, url, depth=1, max_pages=10):
        """Siteyi kopyala"""
        print(Fore.CYAN + "\n" + "=" * 70 + Style.RESET_ALL)
        print(Fore.GREEN + "[+] Site kopyalama başlatılıyor..." + Style.RESET_ALL)
        print(Fore.CYAN + f"[+] Hedef: {url}")
        print(Fore.CYAN + f"[+] Derinlik: {depth}")
        print(Fore.CYAN + f"[+] Maksimum sayfa: {max_pages}")
        print(Fore.CYAN + "=" * 70 + Style.RESET_ALL)
        
        # Ana klasör
        parsed = urlparse(url)
        folder_name = parsed.netloc.replace('.', '_') + '_clone'
        self.create_folder(folder_name)
        
        # Ana sayfayı indir
        self.download_page(url, folder_name)
        
        # İç sayfaları bul (derinlik 1)
        if depth >= 1:
            print(Fore.CYAN + "\n[+] İç sayfalar aranıyor..." + Style.RESET_ALL)
            
            try:
                headers = self.headers.copy()
                headers['User-Agent'] = random.choice(self.user_agents)
                
                response = self.session.get(url, headers=headers, timeout=10)
                soup = BeautifulSoup(response.text, 'html.parser')
                
                found_pages = 0
                for link in soup.find_all('a'):
                    if found_pages >= max_pages:
                        break
                    
                    href = link.get('href')
                    if href:
                        # Tam URL oluştur
                        full_url = urljoin(url, href)
                        
                        # Aynı domain mi?
                        if urlparse(full_url).netloc == parsed.netloc:
                            # Sayfa uzantıları
                            extensions = ['.html', '.php', '.htm', '.asp', '.aspx', '']
                            if any(full_url.endswith(ext) for ext in extensions):
                                if full_url not in self.downloaded:
                                    print(Fore.CYAN + f"\n[+] Sayfa bulundu: {full_url}" + Style.RESET_ALL)
                                    self.download_page(full_url, folder_name)
                                    found_pages += 1
                                    time.sleep(0.5)
            except Exception as e:
                print(Fore.RED + f"[!] İç sayfalar aranırken hata: {e}" + Style.RESET_ALL)
        
        # Sonuçları göster
        self.show_results(folder_name)

    def show_results(self, folder):
        """Sonuçları göster"""
        print(Fore.CYAN + "\n" + "=" * 70 + Style.RESET_ALL)
        print(Fore.RED + "\n📊 KLONLAMA SONUÇLARI" + Style.RESET_ALL)
        print(Fore.CYAN + "=" * 70 + Style.RESET_ALL)
        
        print(Fore.GREEN + f"[+] Başarılı: {len(self.downloaded)} dosya" + Style.RESET_ALL)
        print(Fore.RED + f"[+] Başarısız: {len(self.failed)} dosya" + Style.RESET_ALL)
        print(Fore.CYAN + f"[+] Klasör: {folder}" + Style.RESET_ALL)
        print(Fore.CYAN + "=" * 70 + Style.RESET_ALL)

    def menu(self):
        while True:
            self.banner()
            print("""
╔════════════════════════════════════════════════════════════════════╗
║                    KLONLAMA MODÜLLERİ                            ║
╠════════════════════════════════════════════════════════════════════╣
║  1. 🌐 SAYFA KLONLAMA                                           ║
║  2. 📁 SİTE KLONLAMA (Derinlik)                                 ║
║  3. 🚪 ÇIKIŞ                                                    ║
╚════════════════════════════════════════════════════════════════════╝
            """)
            
            choice = input(Fore.GREEN + "🎯 Seçiminiz (1-3): " + Style.RESET_ALL)
            
            if choice == '1':
                url = input(Fore.CYAN + "🌐 URL: " + Style.RESET_ALL).strip()
                if not url.startswith('http'):
                    url = 'http://' + url
                
                self.downloaded = []
                self.failed = []
                self.total_files = 0
                
                parsed = urlparse(url)
                folder = parsed.netloc.replace('.', '_') + '_page'
                self.download_page(url, folder)
                self.show_results(folder)
                
            elif choice == '2':
                url = input(Fore.CYAN + "🌐 URL: " + Style.RESET_ALL).strip()
                if not url.startswith('http'):
                    url = 'http://' + url
                
                depth = input(Fore.CYAN + "🔢 Derinlik (1-3): " + Style.RESET_ALL).strip()
                try:
                    depth = int(depth)
                    if depth < 1:
                        depth = 1
                    if depth > 3:
                        depth = 3
                except:
                    depth = 1
                
                max_pages = input(Fore.CYAN + "📄 Maksimum sayfa (1-50): " + Style.RESET_ALL).strip()
                try:
                    max_pages = int(max_pages)
                    if max_pages < 1:
                        max_pages = 10
                    if max_pages > 50:
                        max_pages = 50
                except:
                    max_pages = 10
                
                self.downloaded = []
                self.failed = []
                self.total_files = 0
                
                self.clone_site(url, depth, max_pages)
                
            elif choice == '3':
                print(Fore.RED + "\n👋 MORITZ WEBSITE CLONER kapatılıyor..." + Style.RESET_ALL)
                break
                
            else:
                print(Fore.RED + "❌ Geçersiz seçim!" + Style.RESET_ALL)
            
            input(Fore.CYAN + "\nDevam etmek için ENTER..." + Style.RESET_ALL)

if __name__ == "__main__":
    try:
        tool = MoritzCloner()
        tool.menu()
    except KeyboardInterrupt:
        print(Fore.RED + "\n\n[!] Program kapatıldı!" + Style.RESET_ALL)
    except Exception as e:
        print(Fore.RED + f"\n[!] HATA: {e}" + Style.RESET_ALL)
