import csv
import json
import time
import re
import sys
import os
from datetime import datetime
from playwright.sync_api import sync_playwright
from playwright_stealth import Stealth

def extract_anomali(raw_text):
    match = re.search(r'\((.*?)\)', raw_text)
    if match:
        return match.group(1).strip()
    return raw_text.strip()

def main():
    print("=" * 60)
    print("🤖 SCRAPER ANOMALI SE2026 BPS 🤖")
    print("   Created by: Revo Nando, BPS Kabupaten Kepahiang")
    print("=" * 60)
    print()

    # 1. Baca daftar idsubsls dan mapping PML/PPL
    sls_dict = {}
    file_name = 'idsubsls.csv' if os.path.exists('idsubsls.csv') else 'idsubsls.txt'
    
    with open(file_name, 'r', encoding='utf-8') as f:
        for i, line in enumerate(f):
            if i == 0 or not line.strip():
                continue
            
            separator = '\t' if '\t' in line else ','
            parts = line.split(separator)
            
            if len(parts) > 0:
                kode = parts[0].strip()
                if kode.isdigit():
                    kecamatan = parts[2].strip() if len(parts) > 2 else ''
                    desa = parts[3].strip() if len(parts) > 3 else ''
                    nama_sls = parts[4].strip() if len(parts) > 4 else ''
                    pml = parts[8].strip() if len(parts) > 8 else ''
                    ppl = parts[9].strip() if len(parts) > 9 else ''
                    email_pml = parts[6].strip() if len(parts) > 6 else ''
                    email_ppl = parts[7].strip() if len(parts) > 7 else ''
                    
                    sls_dict[kode] = {
                        'pml': pml, 
                        'ppl': ppl,
                        'email_pml': email_pml,
                        'email_ppl': email_ppl,
                        'kecamatan': kecamatan,
                        'desa': desa,
                        'nama_sls': nama_sls
                    }
                    
    all_sls = list(sls_dict.keys())
    
    # 2. Siapkan folder dan file CSV untuk hasil
    if not os.path.exists('output'):
        os.makedirs('output')
        
    today_str = datetime.now().strftime("%Y-%m-%d")
    output_file = f'output/anomali_usaha_{today_str}.csv'
    log_file = f'output/processed_sls_usaha_{today_str}.txt'
    
    processed_sls = set()
    if os.path.exists(log_file):
        with open(log_file, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    processed_sls.add(line.strip())
                    
    sls_list = [k for k in all_sls if k not in processed_sls]
    total_sls = len(sls_list)
    total_all = len(all_sls)
    
    if total_sls == 0:
        print(f"✅ Semua {total_all} SLS sudah berhasil diproses sebelumnya!")
        return
        
    if len(processed_sls) > 0:
        print(f"Melanjutkan scraping. {len(processed_sls)} SLS sudah dicek. Sisa {total_sls} SLS.")
    else:
        print(f"Berhasil membaca {total_sls} SLS unik dari {file_name}")
    
    total_data = 0
    mode = 'a' if os.path.exists(output_file) else 'w'
    
    # Buka Playwright
    with sync_playwright() as p:
        user_data_dir = os.path.join(os.getcwd(), 'playwright_profile')
        browser = p.chromium.launch_persistent_context(
            user_data_dir=user_data_dir,
            headless=False,
            viewport={'width': 1280, 'height': 800},
            args=["--disable-blink-features=AutomationControlled"],
            ignore_default_args=["--enable-automation"]
        )
        
        # Gunakan tab pertama yang terbuka (biasanya ada 1 tab default)
        if len(browser.pages) > 0:
            page = browser.pages[0]
        else:
            page = browser.new_page()
            
        Stealth().apply_stealth_sync(page)
        page.goto("https://dashboard-se2026.apps.bps.go.id/", timeout=60000)
        
        print("=" * 50)
        print("1. Browser Playwright terbuka di background (Mode Stealth).")
        print("2. Sedang mengecek status Sesi...")
        print("=" * 50)
        
        with open(output_file, mode=mode, newline='', encoding='utf-8') as f, open(log_file, mode='a', encoding='utf-8') as log_f:
            writer = csv.writer(f)
            if mode == 'w':
                writer.writerow(['kode_wilayah', 'kecamatan', 'desa', 'nama_sls', 'nama_usaha/keluarga', 'nama_anomali', 'nama_ppl', 'email_ppl', 'nama_pml', 'email_pml', 'link_fasih'])
            
            spinner = ['|', '/', '-', '\\']
            
            for idx, kode_wilayah in enumerate(sls_list):
                url = f"https://dashboard-se2026.apps.bps.go.id/api/mikro/anomali-case?kode_wilayah={kode_wilayah}&indikator=128,129,130,131,132,133,134,135&sudah_indikator=40,41,42,43,44,45,46,46&type=usaha&anomali_no=1,2,3,4,5,6,7,8"
                
                while True:
                    try:
                        # Gunakan browser context untuk hit API secara langsung
                        response = browser.request.get(url, timeout=15000)
                        
                        if response.ok:
                            try:
                                data = response.json()
                                ppl_name = sls_dict[kode_wilayah]['ppl']
                                pml_name = sls_dict[kode_wilayah]['pml']
                                email_ppl = sls_dict[kode_wilayah]['email_ppl']
                                email_pml = sls_dict[kode_wilayah]['email_pml']
                                kecamatan = sls_dict[kode_wilayah]['kecamatan']
                                desa = sls_dict[kode_wilayah]['desa']
                                nama_sls = sls_dict[kode_wilayah]['nama_sls']
                                
                                if data:
                                    for item in data:
                                        kd_wil = item.get('kode_wilayah', kode_wilayah)
                                        nama_usaha = item.get('nama_tercantum', '')
                                        anomali_title = item.get('anomali_title', '')
                                        nama_anomali = extract_anomali(anomali_title)
                                        link_fasih = item.get('link_fasih', '')
                                        
                                        writer.writerow([kd_wil, kecamatan, desa, nama_sls, nama_usaha, nama_anomali, ppl_name, email_ppl, pml_name, email_pml, link_fasih])
                                        total_data += 1
                                    
                                f.flush()
                                
                                processed_sls.add(kode_wilayah)
                                log_f.write(kode_wilayah + '\n')
                                log_f.flush()
                                break # Lanjut SLS berikutnya
                                
                            except Exception:
                                print(f"\n[Error] Gagal parse JSON (HTML/Captcha). Sesi mungkin expired!")
                                print("[Auto] Me-refresh browser... Silakan selesaikan Captcha di browser jika ada.")
                                try:
                                    page.reload()
                                except:
                                    pass
                                time.sleep(10)
                                continue
                                
                        elif response.status == 429:
                            sys.stdout.write(f"\r\033[K[Warning] Rate limited! Tunggu 10 detik...\n")
                            sys.stdout.flush()
                            time.sleep(10)
                            continue
                            
                        elif response.status in [401, 403]:
                            print(f"\n[Error] {response.status} Terdeteksi (Sesi Habis / WAF Block)!")
                            print("Browser tetap terbuka. Silakan buka browser dan login/captcha ulang.")
                            input(">>> TEKAN ENTER DI SINI JIKA SUDAH DIPERBAIKI <<< ")
                            continue
                            
                        else:
                            print(f"\n[Error] Status {response.status} tidak dikenal di SLS {kode_wilayah}")
                            break
                            
                    except Exception as e:
                        print(f"\n[Error] Jaringan/Timeout: {str(e)}")
                        print("Akan mencoba ulang dalam 5 detik...")
                        time.sleep(5)
                        continue
                    
                # Update animasi progress
                progress_percent = int((idx + 1) / total_sls * 100)
                spin = spinner[idx % len(spinner)]
                sys.stdout.write(f"\r\033[K[{spin}] Proses scraping: {progress_percent}% ({idx+1}/{total_sls}) | Total anomali baru: {total_data}")
                sys.stdout.flush()
                time.sleep(0.3)
                
        print(f"\n\n✅ Selesai! Data ditarik sesi ini: {total_data} baris.")
        print(f"Tersimpan di {output_file}")

if __name__ == '__main__':
    main()
