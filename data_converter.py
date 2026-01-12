import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import pandas as pd
from pathlib import Path
import shutil
from datetime import datetime, timedelta
import random
import json

class DataConverterGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("ODS 轉 CSV 資料轉換工具")
        self.root.geometry("1100x600")
        
        # 設定檔路徑
        self.config_file = Path("config.json")
        
        # 載入設定
        self.config = self.load_config()
        self.project_code_mapping = self.config['project_code_mapping']
        self.ods_start_row = self.config['ods_start_row']
        self.ods_header_row = self.config['ods_header_row']
        self.column_mapping = self.config['column_mapping']
        
        # 設定背景色
        self.root.configure(bg='#f0f4f8')
        
        # 設定樣式
        style = ttk.Style()
        style.theme_use('clam')
        
        # 主框架
        main_frame = tk.Frame(root, bg='#f0f4f8')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 設定視窗權重
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)
        
        # 標題區域（跨整個寬度）
        title_frame = tk.Frame(main_frame, bg='#3498db', padx=20, pady=15)
        title_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = tk.Label(title_frame, 
                              text="📊 ODS 轉 CSV 資料轉換工具",
                              font=('Microsoft JhengHei', 24, 'bold'),
                              fg='#ffffff',
                              bg='#3498db')
        title_label.pack()
        
        subtitle_label = tk.Label(title_frame,
                                 text="輕鬆轉換您的資料格式",
                                 font=('Microsoft JhengHei', 12),
                                 fg='#ecf0f1',
                                 bg='#3498db')
        subtitle_label.pack()
        
        # 創建左右兩個容器
        content_container = tk.Frame(main_frame, bg='#f0f4f8')
        content_container.pack(fill=tk.BOTH, expand=True)
        
        # 左側容器（檔案選擇、時間設定、按鈕）
        left_container = tk.Frame(content_container, bg='#f0f4f8')
        left_container.pack(side=tk.LEFT, fill=tk.BOTH, padx=(0, 10))
        
        # 檔案選擇區域（放在左側容器）
        file_frame = tk.Frame(left_container, bg='#ffffff', padx=20, pady=20, relief=tk.RIDGE, bd=1)
        file_frame.pack(fill=tk.X, pady=(0, 15))
        
        # ODS 檔案選擇
        tk.Label(file_frame, text="📁 ODS 檔案:", font=('Microsoft JhengHei', 11, 'bold'),
                fg='#2c3e50', bg='#ffffff', width=10, anchor='w').grid(row=0, column=0, sticky=tk.W, pady=8)
        default_ods = "WRA駐點問題紀錄-1141231.ods"
        self.ods_path = tk.StringVar(value=default_ods)
        ods_entry = ttk.Entry(file_frame, textvariable=self.ods_path, width=28, font=('Microsoft JhengHei', 10))
        ods_entry.grid(row=0, column=1, padx=5)
        ods_btn = tk.Button(file_frame, text="瀏覽", command=self.browse_ods,
                           bg='#95a5a6', fg='#ffffff', font=('Microsoft JhengHei', 10, 'bold'),
                           padx=12, pady=4, relief=tk.FLAT, cursor='hand2')
        ods_btn.grid(row=0, column=2)
        
        # CSV 範本選擇
        tk.Label(file_frame, text="📋 CSV 範本:", font=('Microsoft JhengHei', 11, 'bold'),
                fg='#2c3e50', bg='#ffffff', width=10, anchor='w').grid(row=1, column=0, sticky=tk.W, pady=8)
        self.csv_path = tk.StringVar(value="聯絡單建檔範本.csv")
        csv_entry = ttk.Entry(file_frame, textvariable=self.csv_path, width=28, font=('Microsoft JhengHei', 10))
        csv_entry.grid(row=1, column=1, padx=5)
        csv_btn = tk.Button(file_frame, text="瀏覽", command=self.browse_csv,
                           bg='#95a5a6', fg='#ffffff', font=('Microsoft JhengHei', 10, 'bold'),
                           padx=12, pady=4, relief=tk.FLAT, cursor='hand2')
        csv_btn.grid(row=1, column=2)
        
        # 輸出檔案名稱（預設使用 ODS 檔名）
        tk.Label(file_frame, text="💾 輸出檔案:", font=('Microsoft JhengHei', 11, 'bold'),
                fg='#2c3e50', bg='#ffffff', width=10, anchor='w').grid(row=2, column=0, sticky=tk.W, pady=8)
        default_output = f"{Path(default_ods).stem}輸出結果.csv"
        self.output_path = tk.StringVar(value=default_output)
        output_entry = ttk.Entry(file_frame, textvariable=self.output_path, width=28, font=('Microsoft JhengHei', 10))
        output_entry.grid(row=2, column=1, padx=5, columnspan=2, sticky=tk.W)
        
        # 時間區間設定區域（放在左側容器）
        time_frame = tk.Frame(left_container, bg='#ffffff', padx=20, pady=20, relief=tk.RIDGE, bd=1)
        time_frame.pack(fill=tk.X, pady=(0, 15))
        
        # 時間區間設定標題
        time_title = tk.Label(time_frame, text="⏰ 時間區間設定\n(用於 H 欄和 U 欄)", 
                             font=('Microsoft JhengHei', 12, 'bold'),
                             fg='#2c3e50', bg='#ffffff', justify=tk.LEFT)
        time_title.grid(row=0, column=0, columnspan=3, pady=(0, 12), sticky=tk.W)
        
        # 取得今天的日期（民國年格式）
        today = datetime.now()
        roc_year = today.year - 1911
        today_str = f"{roc_year}/{today.month:02d}/{today.day:02d}"
        
        # 開始時間
        tk.Label(time_frame, text="🕐 開始:", font=('Microsoft JhengHei', 11),
                fg='#34495e', bg='#ffffff', width=8, anchor='w').grid(row=1, column=0, sticky=tk.W, pady=6)
        
        self.start_date = tk.StringVar(value=today_str)
        start_date_entry = ttk.Entry(time_frame, textvariable=self.start_date, width=11, 
                                     font=('Microsoft JhengHei', 10))
        start_date_entry.grid(row=1, column=1, padx=2)
        
        self.start_time = tk.StringVar(value="08:30:00")
        start_time_entry = ttk.Entry(time_frame, textvariable=self.start_time, width=9,
                                     font=('Microsoft JhengHei', 10))
        start_time_entry.grid(row=1, column=2, padx=2)
        
        # 結束時間
        tk.Label(time_frame, text="🕔 結束:", font=('Microsoft JhengHei', 11),
                fg='#34495e', bg='#ffffff', width=8, anchor='w').grid(row=2, column=0, sticky=tk.W, pady=6)
        
        self.end_date = tk.StringVar(value=today_str)
        end_date_entry = ttk.Entry(time_frame, textvariable=self.end_date, width=11,
                                   font=('Microsoft JhengHei', 10))
        end_date_entry.grid(row=2, column=1, padx=2)
        
        self.end_time = tk.StringVar(value="17:30:00")
        end_time_entry = ttk.Entry(time_frame, textvariable=self.end_time, width=9,
                                   font=('Microsoft JhengHei', 10))
        end_time_entry.grid(row=2, column=2, padx=2)
        
        # 格式說明
        hint_label = tk.Label(time_frame, text="💡 114/01/01 08:30:00", 
                             font=('Microsoft JhengHei', 9), 
                             fg='#95a5a6', bg='#ffffff')
        hint_label.grid(row=3, column=0, columnspan=3, pady=(10, 0), sticky=tk.W)
        
        # 設定按鈕區域（三個按鈕並排）
        settings_frame = tk.Frame(left_container, bg='#f0f4f8')
        settings_frame.pack(pady=(0, 10))
        
        # 專案代碼設定按鈕
        mapping_btn = tk.Button(settings_frame, text="⚙️ 專案代碼", command=self.open_mapping_editor,
                               bg='#9b59b6', fg='#ffffff',
                               font=('Microsoft JhengHei', 11, 'bold'),
                               padx=15, pady=10, relief=tk.FLAT, cursor='hand2',
                               activebackground='#8e44ad', activeforeground='#ffffff')
        mapping_btn.pack(side=tk.LEFT, padx=3)
        
        # 為按鈕添加懸停效果
        def on_mapping_enter(e):
            mapping_btn['background'] = '#8e44ad'
        def on_mapping_leave(e):
            mapping_btn['background'] = '#9b59b6'
        mapping_btn.bind("<Enter>", on_mapping_enter)
        mapping_btn.bind("<Leave>", on_mapping_leave)
        
        # 欄位對應設定按鈕
        column_btn = tk.Button(settings_frame, text="🔗 欄位對應", command=self.open_column_mapping_editor,
                              bg='#e67e22', fg='#ffffff',
                              font=('Microsoft JhengHei', 11, 'bold'),
                              padx=15, pady=10, relief=tk.FLAT, cursor='hand2',
                              activebackground='#d35400', activeforeground='#ffffff')
        column_btn.pack(side=tk.LEFT, padx=3)
        
        # 為按鈕添加懸停效果
        def on_column_enter(e):
            column_btn['background'] = '#d35400'
        def on_column_leave(e):
            column_btn['background'] = '#e67e22'
        column_btn.bind("<Enter>", on_column_enter)
        column_btn.bind("<Leave>", on_column_leave)
        
        # 轉換按鈕（與上面兩個按鈕並排）
        convert_btn = tk.Button(settings_frame, text="🚀 開始轉換", command=self.convert_data,
                               bg='#27ae60', fg='#ffffff', 
                               font=('Microsoft JhengHei', 11, 'bold'),
                               padx=15, pady=10, relief=tk.FLAT, cursor='hand2',
                               activebackground='#229954', activeforeground='#ffffff')
        convert_btn.pack(side=tk.LEFT, padx=3)
        
        # 為按鈕添加懸停效果
        def on_convert_enter(e):
            convert_btn['background'] = '#229954'
        def on_convert_leave(e):
            convert_btn['background'] = '#27ae60'
        convert_btn.bind("<Enter>", on_convert_enter)
        convert_btn.bind("<Leave>", on_convert_leave)
        
        # 右側容器（處理狀態）
        right_container = tk.Frame(content_container, bg='#f0f4f8')
        right_container.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)
        
        # 狀態文字區域（放在右側容器）
        status_frame = tk.Frame(right_container, bg='#ffffff', padx=15, pady=15, relief=tk.RIDGE, bd=1)
        status_frame.pack(fill=tk.BOTH, expand=True)
        
        status_title = tk.Label(status_frame, text="📝 執行狀態與日誌", 
                               font=('Microsoft JhengHei', 13, 'bold'),
                               fg='#2c3e50', bg='#ffffff')
        status_title.pack(anchor=tk.W, pady=(0, 10))
        
        # 創建文字區域和滾動條
        text_container = tk.Frame(status_frame, bg='#ffffff')
        text_container.pack(fill=tk.BOTH, expand=True)
        
        scrollbar = tk.Scrollbar(text_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.status_text = tk.Text(text_container, width=50, 
                                   font=('Consolas', 11),
                                   bg='#f8f9fa', fg='#2c3e50',
                                   relief=tk.FLAT, padx=12, pady=12,
                                   yscrollcommand=scrollbar.set, wrap=tk.WORD)
        self.status_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=self.status_text.yview)
        
        # 初始訊息
        self.log_message("✅ 系統就緒，等待執行...")
        self.log_message("📌 請確認檔案路徑和時間設定後，點擊「開始轉換」按鈕")
        
    def browse_ods(self):
        filename = filedialog.askopenfilename(
            title="選擇 ODS 檔案",
            filetypes=[("ODS 檔案", "*.ods"), ("所有檔案", "*.*")]
        )
        if filename:
            self.ods_path.set(filename)
            # 自動設定輸出檔案名稱為 ODS 檔名 + "輸出結果.csv"
            ods_path = Path(filename)
            output_name = f"{ods_path.stem}輸出結果.csv"
            self.output_path.set(output_name)
            
    def browse_csv(self):
        filename = filedialog.askopenfilename(
            title="選擇 CSV 範本",
            filetypes=[("CSV 檔案", "*.csv"), ("所有檔案", "*.*")]
        )
        if filename:
            self.csv_path.set(filename)
            
    def log_message(self, message):
        self.status_text.insert(tk.END, f"{datetime.now().strftime('%H:%M:%S')} - {message}\n")
        self.status_text.see(tk.END)
        self.root.update()
    
    def parse_roc_datetime(self, date_str, time_str):
        """解析民國年日期時間，轉換為 datetime 物件"""
        try:
            # 分割日期 (114/01/01)
            parts = date_str.split('/')
            roc_year = int(parts[0])
            month = int(parts[1])
            day = int(parts[2])
            
            # 民國年轉西元年
            ad_year = roc_year + 1911
            
            # 分割時間 (08:00:00)
            time_parts = time_str.split(':')
            hour = int(time_parts[0])
            minute = int(time_parts[1])
            second = int(time_parts[2])
            
            return datetime(ad_year, month, day, hour, minute, second)
        except Exception as e:
            raise ValueError(f"時間格式錯誤: {date_str} {time_str}，錯誤: {str(e)}")
    
    def format_roc_datetime(self, dt):
        """將 datetime 物件格式化為民國年時間字串"""
        roc_year = dt.year - 1911
        return f"{roc_year}/{dt.month:02d}/{dt.day:02d} {dt.hour:02d}:{dt.minute:02d}:{dt.second:02d}"
    
    def generate_random_datetime(self, start_dt, end_dt):
        """在指定區間內生成隨機時間"""
        delta = end_dt - start_dt
        random_seconds = random.randint(0, int(delta.total_seconds()))
        return start_dt + timedelta(seconds=random_seconds)
    
    def load_config(self):
        """載入設定"""
        default_config = {
            'project_code_mapping': {
                "三分署": "WRAJOPDC",
                "主計室": "WRAJOPD",
                "水特分署": "WRAJOPD"
            },
            'ods_start_row': 2,  # ODS 資料起始列（1-based，第2列開始是資料）
            'ods_header_row': 1,  # ODS 標題列（1-based）
            'column_mapping': {
                'csv_d': 'ods_d',  # CSV D欄 ← ODS D欄
                'csv_e': 'ods_e',  # CSV E欄 ← ODS E欄
                'csv_j': 'ods_f',  # CSV J欄 ← ODS F欄
                'csv_s': 'ods_j'   # CSV S欄 ← ODS J欄
            }
        }
        
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    # 合併預設值和載入的設定
                    for key in default_config:
                        if key not in config:
                            config[key] = default_config[key]
                    return config
            except:
                pass
        return default_config
    
    def save_config(self):
        """儲存設定"""
        try:
            config = {
                'project_code_mapping': self.project_code_mapping,
                'ods_start_row': self.ods_start_row,
                'ods_header_row': self.ods_header_row,
                'column_mapping': self.column_mapping
            }
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
            self.log_message("✓ 設定已儲存")
        except Exception as e:
            messagebox.showerror("錯誤", f"儲存設定失敗:\n{str(e)}")
        
    def convert_data(self):
        try:
            # 清空狀態文字
            self.status_text.delete(1.0, tk.END)
            self.log_message("開始轉換...")
            
            # 解析時間區間
            try:
                start_dt = self.parse_roc_datetime(self.start_date.get(), self.start_time.get())
                end_dt = self.parse_roc_datetime(self.end_date.get(), self.end_time.get())
                
                if start_dt >= end_dt:
                    raise ValueError("開始時間必須早於結束時間")
                
                self.log_message(f"時間區間: {self.start_date.get()} {self.start_time.get()} ~ {self.end_date.get()} {self.end_time.get()}")
            except Exception as e:
                raise ValueError(f"時間設定錯誤: {str(e)}")
            
            # 檢查檔案是否存在
            ods_file = Path(self.ods_path.get())
            csv_file = Path(self.csv_path.get())
            
            if not ods_file.exists():
                raise FileNotFoundError(f"找不到 ODS 檔案: {ods_file}")
            if not csv_file.exists():
                raise FileNotFoundError(f"找不到 CSV 範本: {csv_file}")
                
            self.log_message(f"讀取 ODS 檔案: {ods_file.name}")
            
            # 讀取 ODS 檔案（不指定標題列，完整讀取）
            ods_df_raw = pd.read_excel(ods_file, engine='odf', header=None)
            self.log_message(f"ODS 原始檔案讀取成功，共 {len(ods_df_raw)} 列")
            
            # 使用設定的標題列和資料起始列
            header_row_idx = self.ods_header_row - 1  # 轉換為 0-based 索引
            data_start_idx = self.ods_start_row - 1   # 轉換為 0-based 索引
            
            self.log_message(f"標題列: 第 {self.ods_header_row} 列（索引 {header_row_idx}）")
            self.log_message(f"資料起始: 第 {self.ods_start_row} 列（索引 {data_start_idx}）")
            
            # 顯示前幾列用於調試
            if len(ods_df_raw) > header_row_idx:
                header_preview = ods_df_raw.iloc[header_row_idx, :5].tolist()
                self.log_message(f"ODS 標題列前5個值: {header_preview}")
            
            # 讀取 CSV 範本
            self.log_message(f"讀取 CSV 範本: {csv_file.name}")
            csv_df = pd.read_csv(csv_file, encoding='utf-8-sig')
            self.log_message(f"CSV 範本讀取成功，標題列 + {len(csv_df)} 筆資料")
            
            # 取得 CSV 標題
            csv_header = csv_df.columns.tolist()
            
            # 計算實際資料筆數
            actual_data_rows = len(ods_df_raw) - data_start_idx
            self.log_message(f"ODS 共有 {actual_data_rows} 筆資料需要轉換")
            
            # 建立新的輸出資料框（只保留標題）
            output_data = []
            
            # 取得 CSV 範本的第一筆資料作為範本（如果存在）
            if len(csv_df) > 0:
                template_row = csv_df.iloc[0].copy()
            else:
                # 如果 CSV 沒有範例資料，建立空白範本
                template_row = pd.Series(['' for _ in range(len(csv_header))], index=csv_header)
            
            # 處理每一筆資料
            processed_count = 0
            skipped_count = 0
            
            for i in range(actual_data_rows):
                ods_row_idx = data_start_idx + i  # ODS 資料的索引
                
                # 檢查這一列是否有任何有效資料（檢查 D, E, F, J 欄位）
                has_data = False
                check_columns = [3, 4, 5, 9]  # D, E, F, J 欄位
                for col_idx in check_columns:
                    if col_idx < len(ods_df_raw.columns):
                        value = ods_df_raw.iloc[ods_row_idx, col_idx]
                        if pd.notna(value) and str(value).strip() != '':
                            has_data = True
                            break
                
                # 如果這一列沒有任何資料，跳過
                if not has_data:
                    skipped_count += 1
                    self.log_message(f"  跳過空白列: ODS 第 {ods_row_idx + 1} 列")
                    continue
                
                # 複製範本作為基礎（使用深複製）
                new_row = template_row.copy(deep=True)
                
                # 輔助函數：將欄位字母轉為索引 (A=0, B=1, ..., AA=26, AB=27, ...)
                def col_letter_to_index(col_letter):
                    col = col_letter.replace('ods_', '').upper()
                    if len(col) == 1:
                        return ord(col) - 65
                    elif len(col) == 2 and col[0] == 'A':
                        return 26 + (ord(col[1]) - 65)
                    return 0
                
                # CSV D欄 (組室名稱) ← ODS 對應欄位
                # 同時根據機關單位設定 C欄的專案代碼
                ods_d_idx = col_letter_to_index(self.column_mapping['csv_d'])
                if len(ods_df_raw.columns) > ods_d_idx:
                    value = ods_df_raw.iloc[ods_row_idx, ods_d_idx]
                    if pd.notna(value) and str(value).strip() != '':
                        unit_name = str(value).strip()
                        new_row.iloc[3] = unit_name  # CSV D欄
                        
                        # 查找對應的專案代碼並填入 C欄
                        project_code = self.project_code_mapping.get(unit_name, '')
                        if project_code:
                            new_row.iloc[2] = project_code  # CSV C欄
                            self.log_message(f"  第{processed_count+1}筆 D欄: {unit_name} → C欄: {project_code}")
                        else:
                            self.log_message(f"  第{processed_count+1}筆 D欄: {unit_name} (未設定專案代碼)")
                
                # CSV E欄 (提出人) ← ODS 對應欄位，第二個字改為 O
                ods_e_idx = col_letter_to_index(self.column_mapping['csv_e'])
                if len(ods_df_raw.columns) > ods_e_idx:
                    value = ods_df_raw.iloc[ods_row_idx, ods_e_idx]
                    if pd.notna(value) and str(value).strip() != '':
                        original_name = str(value).strip()
                        if len(original_name) >= 2:
                            masked_name = original_name[0] + 'O' + (original_name[2:] if len(original_name) > 2 else '')
                            new_row.iloc[4] = masked_name  # CSV E欄
                            self.log_message(f"  第{processed_count+1}筆 E欄: {original_name} -> {masked_name}")
                        else:
                            new_row.iloc[4] = original_name
                
                # CSV J欄 (問題說明) ← ODS 對應欄位
                ods_j_idx = col_letter_to_index(self.column_mapping['csv_j'])
                if len(ods_df_raw.columns) > ods_j_idx:
                    value = ods_df_raw.iloc[ods_row_idx, ods_j_idx]
                    if pd.notna(value) and str(value).strip() != '':
                        new_row.iloc[9] = value  # CSV J欄
                        preview = str(value)[:30] + '...' if len(str(value)) > 30 else str(value)
                        ods_col = self.column_mapping['csv_j'].replace('ods_', '').upper()
                        self.log_message(f"  第{processed_count+1}筆 ODS {ods_col}->CSV J: {preview}")
                
                # CSV S欄 (處理說明) ← ODS 對應欄位
                ods_s_idx = col_letter_to_index(self.column_mapping['csv_s'])
                if len(ods_df_raw.columns) > ods_s_idx:
                    value = ods_df_raw.iloc[ods_row_idx, ods_s_idx]
                    if pd.notna(value) and str(value).strip() != '':
                        new_row.iloc[18] = value  # CSV S欄
                        preview = str(value)[:30] + '...' if len(str(value)) > 30 else str(value)
                        ods_col = self.column_mapping['csv_s'].replace('ods_', '').upper()
                        self.log_message(f"  第{processed_count+1}筆 ODS {ods_col}->CSV S: {preview}")
                
                # H欄 - 生成隨機時間 (提出時間) - 索引7
                random_time_1 = self.generate_random_datetime(start_dt, end_dt)
                new_row.iloc[7] = self.format_roc_datetime(random_time_1)
                self.log_message(f"  第{processed_count+1}筆 H欄(提出時間): {self.format_roc_datetime(random_time_1)}")
                
                # U欄 - 生成隨機時間 (結案時間) - 索引20
                # 結案時間應該晚於提出時間，所以從提出時間到結束時間之間生成
                random_time_2 = self.generate_random_datetime(random_time_1, end_dt)
                new_row.iloc[20] = self.format_roc_datetime(random_time_2)
                self.log_message(f"  第{processed_count+1}筆 U欄(結案時間): {self.format_roc_datetime(random_time_2)}")
                
                output_data.append(new_row)
                processed_count += 1
            
            if skipped_count > 0:
                self.log_message(f"已跳過 {skipped_count} 列空白資料")
            
            # 建立輸出 DataFrame
            output_df = pd.DataFrame(output_data, columns=csv_header)
            self.log_message(f"✓ 成功處理 {processed_count} 筆資料")
            
            # 儲存輸出檔案
            output_file = Path(self.output_path.get())
            self.log_message(f"儲存輸出檔案: {output_file.name}")
            output_df.to_csv(output_file, index=False, encoding='utf-8-sig')
            
            self.log_message("✓ 轉換完成！")
            messagebox.showinfo("成功", f"資料轉換完成！\n輸出檔案: {output_file}")
            
        except Exception as e:
            self.log_message(f"✗ 錯誤: {str(e)}")
            messagebox.showerror("錯誤", f"轉換失敗:\n{str(e)}")
    
    def open_mapping_editor(self):
        """開啟專案代碼對應編輯器"""
        editor = tk.Toplevel(self.root)
        editor.title("專案代碼對應設定")
        editor.geometry("500x400")
        editor.configure(bg='#f0f4f8')
        
        # 標題
        title_frame = tk.Frame(editor, bg='#3498db', padx=15, pady=10)
        title_frame.pack(fill=tk.X)
        tk.Label(title_frame, text="⚙️ 專案代碼對應設定", 
                font=('Microsoft JhengHei', 12, 'bold'),
                fg='#ffffff', bg='#3498db').pack()
        
        # 說明
        info_frame = tk.Frame(editor, bg='#ffffff', padx=15, pady=10)
        info_frame.pack(fill=tk.X, padx=10, pady=10)
        tk.Label(info_frame, 
                text="設定 ODS D欄（機關單位）對應到 CSV C欄（專案代碼）",
                font=('Microsoft JhengHei', 9),
                fg='#555555', bg='#ffffff').pack()
        
        # 列表框架
        list_frame = tk.Frame(editor, bg='#ffffff', padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # 建立列表
        columns = ('unit', 'code')
        tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        tree.heading('unit', text='機關單位')
        tree.heading('code', text='專案代碼')
        tree.column('unit', width=200)
        tree.column('code', width=250)
        
        # 滾動條
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # 重新載入列表
        def refresh_list():
            tree.delete(*tree.get_children())
            for unit, code in self.project_code_mapping.items():
                tree.insert('', tk.END, values=(unit, code))
        
        # 新增對應
        def add_mapping():
            add_window = tk.Toplevel(editor)
            add_window.title("新增對應")
            add_window.geometry("350x200")
            add_window.configure(bg='#f0f4f8')
            
            tk.Label(add_window, text="機關單位:", font=('Microsoft JhengHei', 10),
                    bg='#f0f4f8').grid(row=0, column=0, padx=10, pady=10, sticky=tk.W)
            unit_entry = ttk.Entry(add_window, width=25, font=('Microsoft JhengHei', 9))
            unit_entry.grid(row=0, column=1, padx=10, pady=10)
            
            tk.Label(add_window, text="專案代碼:", font=('Microsoft JhengHei', 10),
                    bg='#f0f4f8').grid(row=1, column=0, padx=10, pady=10, sticky=tk.W)
            code_entry = ttk.Entry(add_window, width=25, font=('Microsoft JhengHei', 9))
            code_entry.grid(row=1, column=1, padx=10, pady=10)
            
            def save_new():
                unit = unit_entry.get().strip()
                code = code_entry.get().strip()
                if unit and code:
                    self.project_code_mapping[unit] = code
                    self.save_config()
                    refresh_list()
                    add_window.destroy()
                else:
                    messagebox.showwarning("警告", "請填寫完整資訊")
            
            tk.Button(add_window, text="確定", command=save_new,
                     bg='#27ae60', fg='#ffffff', font=('Microsoft JhengHei', 10, 'bold'),
                     padx=20, pady=5, cursor='hand2').grid(row=2, column=0, columnspan=2, pady=20)
        
        # 刪除對應
        def delete_mapping():
            selected = tree.selection()
            if selected:
                item = tree.item(selected[0])
                unit = item['values'][0]
                if messagebox.askyesno("確認", f"確定要刪除「{unit}」的對應嗎？"):
                    del self.project_code_mapping[unit]
                    self.save_config()
                    refresh_list()
            else:
                messagebox.showwarning("警告", "請選擇要刪除的項目")
        
        # 按鈕框架
        btn_frame = tk.Frame(editor, bg='#f0f4f8')
        btn_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        tk.Button(btn_frame, text="➕ 新增", command=add_mapping,
                 bg='#3498db', fg='#ffffff', font=('Microsoft JhengHei', 10, 'bold'),
                 padx=15, pady=5, cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="🗑️ 刪除", command=delete_mapping,
                 bg='#e74c3c', fg='#ffffff', font=('Microsoft JhengHei', 10, 'bold'),
                 padx=15, pady=5, cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="關閉", command=editor.destroy,
                 bg='#95a5a6', fg='#ffffff', font=('Microsoft JhengHei', 10, 'bold'),
                 padx=15, pady=5, cursor='hand2').pack(side=tk.RIGHT, padx=5)
        
        refresh_list()
    
    def open_column_mapping_editor(self):
        """開啟欄位對應設定編輯器"""
        editor = tk.Toplevel(self.root)
        editor.title("欄位對應設定")
        editor.geometry("550x450")
        editor.configure(bg='#f0f4f8')
        
        # 標題
        title_frame = tk.Frame(editor, bg='#3498db', padx=15, pady=10)
        title_frame.pack(fill=tk.X)
        tk.Label(title_frame, text="🔗 欄位對應設定", 
                font=('Microsoft JhengHei', 12, 'bold'),
                fg='#ffffff', bg='#3498db').pack()
        
        # 主內容框架
        content_frame = tk.Frame(editor, bg='#ffffff', padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)
        
        # ODS 起始設定
        tk.Label(content_frame, text="📊 ODS 檔案設定", 
                font=('Microsoft JhengHei', 11, 'bold'),
                fg='#2c3e50', bg='#ffffff').grid(row=0, column=0, columnspan=3, sticky=tk.W, pady=(0, 10))
        
        tk.Label(content_frame, text="標題列位置:", 
                font=('Microsoft JhengHei', 9),
                fg='#555555', bg='#ffffff').grid(row=1, column=0, sticky=tk.W, pady=5)
        
        header_row_var = tk.StringVar(value=str(self.ods_header_row))
        header_spinbox = ttk.Spinbox(content_frame, from_=1, to=10, textvariable=header_row_var, 
                                     width=10, font=('Microsoft JhengHei', 9))
        header_spinbox.grid(row=1, column=1, sticky=tk.W, padx=10)
        tk.Label(content_frame, text="(第幾列是標題)", 
                font=('Microsoft JhengHei', 8), fg='#95a5a6', bg='#ffffff').grid(row=1, column=2, sticky=tk.W)
        
        tk.Label(content_frame, text="資料起始列:", 
                font=('Microsoft JhengHei', 9),
                fg='#555555', bg='#ffffff').grid(row=2, column=0, sticky=tk.W, pady=5)
        
        start_row_var = tk.StringVar(value=str(self.ods_start_row))
        start_spinbox = ttk.Spinbox(content_frame, from_=1, to=20, textvariable=start_row_var, 
                                    width=10, font=('Microsoft JhengHei', 9))
        start_spinbox.grid(row=2, column=1, sticky=tk.W, padx=10)
        tk.Label(content_frame, text="(資料從第幾列開始)", 
                font=('Microsoft JhengHei', 8), fg='#95a5a6', bg='#ffffff').grid(row=2, column=2, sticky=tk.W)
        
        # 分隔線
        ttk.Separator(content_frame, orient='horizontal').grid(row=3, column=0, columnspan=3, 
                                                                sticky=(tk.W, tk.E), pady=15)
        
        # 欄位對應設定
        tk.Label(content_frame, text="🔗 欄位對應關係", 
                font=('Microsoft JhengHei', 11, 'bold'),
                fg='#2c3e50', bg='#ffffff').grid(row=4, column=0, columnspan=3, sticky=tk.W, pady=(0, 10))
        
        # 欄位選項（A-Z, AA-AZ）
        columns = [chr(i) for i in range(65, 91)]  # A-Z
        columns += [f'A{chr(i)}' for i in range(65, 91)]  # AA-AZ
        
        # CSV D欄 (組室名稱)
        tk.Label(content_frame, text="CSV D欄 (組室名稱) ←", 
                font=('Microsoft JhengHei', 9),
                fg='#555555', bg='#ffffff').grid(row=5, column=0, sticky=tk.W, pady=8)
        
        csv_d_var = tk.StringVar(value=self.column_mapping['csv_d'].replace('ods_', '').upper())
        csv_d_combo = ttk.Combobox(content_frame, textvariable=csv_d_var, values=columns, 
                                   width=8, font=('Microsoft JhengHei', 9), state='readonly')
        csv_d_combo.grid(row=5, column=1, sticky=tk.W, padx=10)
        tk.Label(content_frame, text="ODS 欄", 
                font=('Microsoft JhengHei', 9), fg='#3498db', bg='#ffffff').grid(row=5, column=2, sticky=tk.W)
        
        # CSV E欄 (提出人)
        tk.Label(content_frame, text="CSV E欄 (提出人) ←", 
                font=('Microsoft JhengHei', 9),
                fg='#555555', bg='#ffffff').grid(row=6, column=0, sticky=tk.W, pady=8)
        
        csv_e_var = tk.StringVar(value=self.column_mapping['csv_e'].replace('ods_', '').upper())
        csv_e_combo = ttk.Combobox(content_frame, textvariable=csv_e_var, values=columns, 
                                   width=8, font=('Microsoft JhengHei', 9), state='readonly')
        csv_e_combo.grid(row=6, column=1, sticky=tk.W, padx=10)
        tk.Label(content_frame, text="ODS 欄", 
                font=('Microsoft JhengHei', 9), fg='#3498db', bg='#ffffff').grid(row=6, column=2, sticky=tk.W)
        
        # CSV J欄 (問題說明)
        tk.Label(content_frame, text="CSV J欄 (問題說明) ←", 
                font=('Microsoft JhengHei', 9),
                fg='#555555', bg='#ffffff').grid(row=7, column=0, sticky=tk.W, pady=8)
        
        csv_j_var = tk.StringVar(value=self.column_mapping['csv_j'].replace('ods_', '').upper())
        csv_j_combo = ttk.Combobox(content_frame, textvariable=csv_j_var, values=columns, 
                                   width=8, font=('Microsoft JhengHei', 9), state='readonly')
        csv_j_combo.grid(row=7, column=1, sticky=tk.W, padx=10)
        tk.Label(content_frame, text="ODS 欄", 
                font=('Microsoft JhengHei', 9), fg='#3498db', bg='#ffffff').grid(row=7, column=2, sticky=tk.W)
        
        # CSV S欄 (處理說明)
        tk.Label(content_frame, text="CSV S欄 (處理說明) ←", 
                font=('Microsoft JhengHei', 9),
                fg='#555555', bg='#ffffff').grid(row=8, column=0, sticky=tk.W, pady=8)
        
        csv_s_var = tk.StringVar(value=self.column_mapping['csv_s'].replace('ods_', '').upper())
        csv_s_combo = ttk.Combobox(content_frame, textvariable=csv_s_var, values=columns, 
                                   width=8, font=('Microsoft JhengHei', 9), state='readonly')
        csv_s_combo.grid(row=8, column=1, sticky=tk.W, padx=10)
        tk.Label(content_frame, text="ODS 欄", 
                font=('Microsoft JhengHei', 9), fg='#3498db', bg='#ffffff').grid(row=8, column=2, sticky=tk.W)
        
        # 儲存按鈕
        def save_mapping():
            try:
                # 儲存 ODS 設定
                self.ods_header_row = int(header_row_var.get())
                self.ods_start_row = int(start_row_var.get())
                
                # 儲存欄位對應
                self.column_mapping = {
                    'csv_d': f'ods_{csv_d_var.get().lower()}',
                    'csv_e': f'ods_{csv_e_var.get().lower()}',
                    'csv_j': f'ods_{csv_j_var.get().lower()}',
                    'csv_s': f'ods_{csv_s_var.get().lower()}'
                }
                
                self.save_config()
                messagebox.showinfo("成功", "欄位對應設定已儲存！")
                editor.destroy()
            except Exception as e:
                messagebox.showerror("錯誤", f"儲存失敗:\n{str(e)}")
        
        # 按鈕框架
        btn_frame = tk.Frame(editor, bg='#f0f4f8')
        btn_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        tk.Button(btn_frame, text="💾 儲存", command=save_mapping,
                 bg='#27ae60', fg='#ffffff', font=('Microsoft JhengHei', 10, 'bold'),
                 padx=25, pady=8, cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        tk.Button(btn_frame, text="取消", command=editor.destroy,
                 bg='#95a5a6', fg='#ffffff', font=('Microsoft JhengHei', 10, 'bold'),
                 padx=25, pady=8, cursor='hand2').pack(side=tk.RIGHT, padx=5)

def main():
    root = tk.Tk()
    app = DataConverterGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
