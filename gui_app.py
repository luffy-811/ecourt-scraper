"""
eCourts Cause List Viewer - GUI Application
Modern UI for fetching cause lists from eCourts India
Saves results as HTML, JSON, and Text files
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime
import threading
import os
import json
from PIL import Image, ImageTk
from bs4 import BeautifulSoup
import io

from ecourts_scraper import ECourtsScraper


class ECourtsCauseListApp:
    """Main application class for eCourts Cause List Viewer"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("eCourts Cause List Viewer")
        self.root.geometry("900x800")
        self.root.resizable(True, True)
        
        # Initialize scraper
        self.scraper = ECourtsScraper()
        
        # Store data
        self.states = []
        self.districts = []
        self.complexes = []
        self.courts = []
        self.captcha_image = None
        
        # Variables
        self.selected_state_code = tk.StringVar()
        self.selected_district_code = tk.StringVar()
        self.selected_complex_code = tk.StringVar()
        self.selected_court_code = tk.StringVar()
        self.captcha_var = tk.StringVar()
        self.list_type_var = tk.StringVar(value="civil")
        self.bulk_download_var = tk.BooleanVar(value=False)
        self.date_var = tk.StringVar(value=datetime.now().strftime("%d-%m-%Y"))
        
        # Setup UI
        self.setup_ui()
        
        # Load initial data
        self.load_states()
    
    def setup_ui(self):
        """Setup the user interface"""
        
        # Main container with padding
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        
        # Title
        title_label = ttk.Label(main_frame, text="eCourts Cause List Viewer", 
                               font=('Arial', 16, 'bold'))
        title_label.grid(row=0, column=0, columnspan=2, pady=(0, 20))
        
        row = 1
        
        # State Selection
        ttk.Label(main_frame, text="State:", font=('Arial', 10, 'bold')).grid(
            row=row, column=0, sticky=tk.W, pady=5)
        self.state_combo = ttk.Combobox(main_frame, width=50, state='readonly')
        self.state_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        self.state_combo.bind('<<ComboboxSelected>>', self.on_state_selected)
        row += 1
        
        # District Selection
        ttk.Label(main_frame, text="District:", font=('Arial', 10, 'bold')).grid(
            row=row, column=0, sticky=tk.W, pady=5)
        self.district_combo = ttk.Combobox(main_frame, width=50, state='readonly')
        self.district_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        self.district_combo.bind('<<ComboboxSelected>>', self.on_district_selected)
        row += 1
        
        # Court Complex Selection
        ttk.Label(main_frame, text="Court Complex:", font=('Arial', 10, 'bold')).grid(
            row=row, column=0, sticky=tk.W, pady=5)
        self.complex_combo = ttk.Combobox(main_frame, width=50, state='readonly')
        self.complex_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        self.complex_combo.bind('<<ComboboxSelected>>', self.on_complex_selected)
        row += 1
        
        # Court Name Selection
        ttk.Label(main_frame, text="Court Name:", font=('Arial', 10, 'bold')).grid(
            row=row, column=0, sticky=tk.W, pady=5)
        self.court_combo = ttk.Combobox(main_frame, width=50, state='readonly')
        self.court_combo.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        row += 1
        
        # Separator
        ttk.Separator(main_frame, orient='horizontal').grid(
            row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=15)
        row += 1
        
        # Date Selection
        ttk.Label(main_frame, text="Date (DD-MM-YYYY):", font=('Arial', 10, 'bold')).grid(
            row=row, column=0, sticky=tk.W, pady=5)
        date_frame = ttk.Frame(main_frame)
        date_frame.grid(row=row, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 0))
        self.date_entry = ttk.Entry(date_frame, textvariable=self.date_var, width=20)
        self.date_entry.pack(side=tk.LEFT)
        ttk.Label(date_frame, text="(Today's date by default)", 
                 font=('Arial', 8, 'italic')).pack(side=tk.LEFT, padx=(10, 0))
        row += 1
        
        # List Type Selection
        ttk.Label(main_frame, text="List Type:", font=('Arial', 10, 'bold')).grid(
            row=row, column=0, sticky=tk.W, pady=5)
        type_frame = ttk.Frame(main_frame)
        type_frame.grid(row=row, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        ttk.Radiobutton(type_frame, text="Civil", variable=self.list_type_var, 
                       value="civil").pack(side=tk.LEFT, padx=(0, 20))
        ttk.Radiobutton(type_frame, text="Criminal", variable=self.list_type_var, 
                       value="criminal").pack(side=tk.LEFT)
        row += 1
        
        # Bulk Download Option
        bulk_check = ttk.Checkbutton(main_frame, 
                                     text="Download all courts in complex (bulk download)",
                                     variable=self.bulk_download_var,
                                     command=self.on_bulk_toggle)
        bulk_check.grid(row=row, column=0, columnspan=2, sticky=tk.W, pady=10)
        row += 1
        
        # Separator
        ttk.Separator(main_frame, orient='horizontal').grid(
            row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=15)
        row += 1
        
        # CAPTCHA Section
        captcha_frame = ttk.LabelFrame(main_frame, text="CAPTCHA Verification", padding="10")
        captcha_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        captcha_frame.columnconfigure(1, weight=1)
        row += 1
        
        # CAPTCHA Image
        self.captcha_label = ttk.Label(captcha_frame, text="Click 'Load CAPTCHA' to fetch image")
        self.captcha_label.grid(row=0, column=0, columnspan=2, pady=10)
        
        # Load CAPTCHA Button
        self.load_captcha_btn = ttk.Button(captcha_frame, text="Load CAPTCHA", 
                                           command=self.load_captcha)
        self.load_captcha_btn.grid(row=1, column=0, columnspan=2, pady=5)
        
        # CAPTCHA Entry
        ttk.Label(captcha_frame, text="Enter CAPTCHA:").grid(
            row=2, column=0, sticky=tk.W, pady=5)
        self.captcha_entry = ttk.Entry(captcha_frame, textvariable=self.captcha_var, width=20)
        self.captcha_entry.grid(row=2, column=1, sticky=tk.W, pady=5, padx=(10, 0))
        
        # Action Buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.grid(row=row, column=0, columnspan=2, pady=20)
        row += 1
        
        self.show_btn = ttk.Button(button_frame, text="Show Cause List", 
                                   command=self.show_cause_list,
                                   style='Accent.TButton')
        self.show_btn.pack(side=tk.LEFT, padx=5)
        
        ttk.Button(button_frame, text="Clear", 
                  command=self.clear_form).pack(side=tk.LEFT, padx=5)
        
        # Progress Bar
        self.progress = ttk.Progressbar(main_frame, mode='indeterminate')
        self.progress.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=10)
        row += 1
        
        # Status Label
        self.status_label = ttk.Label(main_frame, text="Ready", 
                                     font=('Arial', 9, 'italic'))
        self.status_label.grid(row=row, column=0, columnspan=2, pady=5)
        row += 1
        
        # Log Text Area
        log_frame = ttk.LabelFrame(main_frame, text="Log", padding="5")
        log_frame.grid(row=row, column=0, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), pady=10)
        main_frame.rowconfigure(row, weight=1)
        
        self.log_text = tk.Text(log_frame, height=10, wrap=tk.WORD, state='disabled')
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        scrollbar = ttk.Scrollbar(log_frame, command=self.log_text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.log_text.config(yscrollcommand=scrollbar.set)
    
    def log_message(self, message):
        """Add message to log"""
        self.log_text.config(state='normal')
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert(tk.END, f"[{timestamp}] {message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state='disabled')
    
    def update_status(self, message):
        """Update status label"""
        self.status_label.config(text=message)
        self.root.update_idletasks()
    
    def load_states(self):
        """Load states in background thread"""
        def fetch():
            self.update_status("Loading states...")
            self.progress.start()
            self.states = self.scraper.get_states()
            
            if self.states:
                state_names = [s['name'] for s in self.states]
                self.state_combo['values'] = state_names
                self.log_message(f"Loaded {len(self.states)} states")
                self.update_status("States loaded successfully")
            else:
                self.log_message("Failed to load states")
                self.update_status("Error loading states")
                messagebox.showerror("Error", "Failed to load states. Please check your internet connection.")
            
            self.progress.stop()
        
        threading.Thread(target=fetch, daemon=True).start()
    
    def on_state_selected(self, event):
        """Handle state selection"""
        selected_name = self.state_combo.get()
        state = next((s for s in self.states if s['name'] == selected_name), None)
        
        if state:
            self.selected_state_code.set(state['code'])
            self.district_combo.set('')
            self.complex_combo.set('')
            self.court_combo.set('')
            self.load_districts(state['code'])
    
    def load_districts(self, state_code):
        """Load districts for selected state"""
        def fetch():
            self.update_status("Loading districts...")
            self.progress.start()
            self.districts = self.scraper.get_districts(state_code)
            
            if self.districts:
                district_names = [d['name'] for d in self.districts]
                self.district_combo['values'] = district_names
                self.log_message(f"Loaded {len(self.districts)} districts")
                self.update_status("Districts loaded successfully")
            else:
                self.log_message("No districts found")
                self.update_status("No districts available")
            
            self.progress.stop()
        
        threading.Thread(target=fetch, daemon=True).start()
    
    def on_district_selected(self, event):
        """Handle district selection"""
        selected_name = self.district_combo.get()
        district = next((d for d in self.districts if d['name'] == selected_name), None)
        
        if district:
            self.selected_district_code.set(district['code'])
            self.complex_combo.set('')
            self.court_combo.set('')
            self.load_complexes(self.selected_state_code.get(), district['code'])
    
    def load_complexes(self, state_code, district_code):
        """Load court complexes"""
        def fetch():
            self.update_status("Loading court complexes...")
            self.progress.start()
            self.complexes = self.scraper.get_court_complexes(state_code, district_code)
            
            if self.complexes:
                complex_names = [c['name'] for c in self.complexes]
                self.complex_combo['values'] = complex_names
                self.log_message(f"Loaded {len(self.complexes)} court complexes")
                self.update_status("Court complexes loaded successfully")
            else:
                self.log_message("No court complexes found")
                self.update_status("No court complexes available")
            
            self.progress.stop()
        
        threading.Thread(target=fetch, daemon=True).start()
    
    def on_complex_selected(self, event):
        """Handle court complex selection"""
        selected_name = self.complex_combo.get()
        complex_obj = next((c for c in self.complexes if c['name'] == selected_name), None)
        
        if complex_obj:
            self.selected_complex_code.set(complex_obj['code'])
            self.court_combo.set('')
            self.load_courts(self.selected_state_code.get(), 
                           self.selected_district_code.get(), 
                           complex_obj['code'])
    
    def load_courts(self, state_code, district_code, complex_code):
        """Load courts in selected complex"""
        def fetch():
            self.update_status("Loading courts...")
            self.progress.start()
            self.courts = self.scraper.get_courts(state_code, district_code, complex_code)
            
            if self.courts:
                court_names = [c['name'] for c in self.courts]
                self.court_combo['values'] = court_names
                self.log_message(f"Loaded {len(self.courts)} courts")
                self.update_status("Courts loaded successfully")
            else:
                self.log_message("No courts found")
                self.update_status("No courts available")
            
            self.progress.stop()
        
        threading.Thread(target=fetch, daemon=True).start()
    
    def on_bulk_toggle(self):
        """Handle bulk download toggle"""
        if self.bulk_download_var.get():
            self.court_combo.config(state='disabled')
            self.log_message("Bulk download enabled - will download all courts in complex")
        else:
            self.court_combo.config(state='readonly')
    
    def load_captcha(self):
        """Load CAPTCHA image"""
        def fetch():
            self.update_status("Checking eCourts availability...")
            self.progress.start()
            
            try:
                # First test if eCourts is accessible
                is_available, availability_msg = self.scraper.test_ecourts_availability()
                
                if not is_available:
                    self.log_message(f"✗ {availability_msg}")
                    self.update_status("eCourts not accessible")
                    self.progress.stop()
                    
                    messagebox.showerror(
                        "eCourts Not Accessible",
                        f"❌ Cannot access eCourts website\n\n"
                        f"{availability_msg}\n\n"
                        f"SUGGESTIONS:\n"
                        f"1. Check your internet connection\n"
                        f"2. Try accessing manually in browser:\n"
                        f"   https://services.ecourts.gov.in/ecourtindia_v6/\n"
                        f"3. Wait 5-10 minutes and try again\n"
                        f"4. eCourts may be under maintenance - try later"
                    )
                    return
                
                # eCourts is accessible, now try to load CAPTCHA
                self.update_status("Loading CAPTCHA...")
                self.log_message("✓ eCourts is accessible, loading CAPTCHA...")
                
                img, timestamp = self.scraper.get_captcha()
                
                if img:
                    self.captcha_image = img
                    # Resize for display
                    display_img = img.resize((200, 80), Image.Resampling.LANCZOS)
                    photo = ImageTk.PhotoImage(display_img)
                    self.captcha_label.config(image=photo, text="")
                    self.captcha_label.image = photo  # Keep a reference
                    self.log_message("✓ CAPTCHA loaded successfully")
                    self.update_status("CAPTCHA loaded - please enter the text")
                    self.captcha_entry.focus()
                else:
                    self.log_message("✗ Failed to load CAPTCHA")
                    self.update_status("Error loading CAPTCHA")
                    messagebox.showerror("Error", "Failed to load CAPTCHA. Please try again.")
            
            except Exception as e:
                error_msg = str(e)
                self.log_message(f"✗ Error loading CAPTCHA: {error_msg}")
                self.update_status("Error loading CAPTCHA")
                
                # Show error message to user
                messagebox.showerror("CAPTCHA Load Error", error_msg)
            
            finally:
                self.progress.stop()
        
        threading.Thread(target=fetch, daemon=True).start()
    
    def validate_inputs(self):
        """Validate all required inputs"""
        if not self.selected_state_code.get():
            messagebox.showwarning("Validation Error", "Please select a state")
            return False
        
        if not self.selected_district_code.get():
            messagebox.showwarning("Validation Error", "Please select a district")
            return False
        
        if not self.selected_complex_code.get():
            messagebox.showwarning("Validation Error", "Please select a court complex")
            return False
        
        if not self.bulk_download_var.get() and not self.court_combo.get():
            messagebox.showwarning("Validation Error", "Please select a court or enable bulk download")
            return False
        
        if not self.date_var.get():
            messagebox.showwarning("Validation Error", "Please enter a date")
            return False
        
        # Validate date format
        try:
            datetime.strptime(self.date_var.get(), "%d-%m-%Y")
        except ValueError:
            messagebox.showwarning("Validation Error", "Invalid date format. Use DD-MM-YYYY")
            return False
        
        if not self.captcha_var.get():
            messagebox.showwarning("Validation Error", "Please enter CAPTCHA")
            return False
        
        return True
    
    def show_cause_list(self):
        """Show cause list in a new window"""
        if not self.validate_inputs():
            return
        
        def fetch_and_display():
            try:
                self.show_btn.config(state='disabled')
                self.progress.start()
                
                state_code = self.selected_state_code.get()
                district_code = self.selected_district_code.get()
                complex_code = self.selected_complex_code.get()
                date_str = self.date_var.get()
                captcha = self.captcha_var.get()
                list_type = self.list_type_var.get()
                
                if self.bulk_download_var.get():
                    self.log_message("⚠️ Bulk mode not supported")
                    messagebox.showwarning("Bulk Mode Not Supported", 
                                         "Bulk mode requires a fresh CAPTCHA for each court.\n\n"
                                         "Please use single court mode to fetch cause lists.")
                    return
                
                # Single court fetch
                selected_court_name = self.court_combo.get()
                court = next((c for c in self.courts if c['name'] == selected_court_name), None)
                
                if not court:
                    messagebox.showerror("Error", "Selected court not found")
                    return
                
                self.log_message(f"Fetching cause list for: {court['name']}")
                self.update_status("Fetching cause list...")
                
                # Get cause list data
                result = self.scraper.get_cause_list(
                    state_code, district_code, complex_code,
                    court['code'], date_str, captcha, list_type
                )
                
                if result and result.get('success'):
                    html_content = result.get('html', '')
                    
                    # Extract text from HTML
                    soup = BeautifulSoup(html_content, 'html.parser')
                    
                    # Display in console
                    print("\n" + "="*80)
                    print(f"CAUSE LIST FETCHED SUCCESSFULLY")
                    print("="*80)
                    print(f"Court: {court['name']}")
                    print(f"Date: {date_str}")
                    print(f"Type: {list_type.upper()}")
                    print("="*80 + "\n")
                    
                    self.log_message(f"✓ Cause list fetched successfully!")
                    self.update_status("Fetch complete")
                    
                    # Display results in new window
                    self.display_results_window(court['name'], date_str, list_type, html_content, soup)
                    
                else:
                    error_msg = result.get('error', 'Unknown error') if result else 'Failed to fetch cause list'
                    self.log_message(f"✗ Fetch failed: {error_msg}")
                    self.update_status("Fetch failed")
                    print(f"\n❌ ERROR: {error_msg}\n")
                    
                    # Provide specific help for Invalid Request error
                    if "invalid request" in error_msg.lower():
                        detailed_msg = (
                            "❌ Invalid Request Error\n\n"
                            "This usually happens when:\n"
                            "1. CAPTCHA expired before submission\n"
                            "2. Session timed out\n"
                            "3. Too much time passed between loading CAPTCHA and clicking 'Show Cause List'\n\n"
                            "SOLUTION:\n"
                            "• Click 'Load CAPTCHA' button again\n"
                            "• Wait for new CAPTCHA to appear\n"
                            "• Enter it quickly (within 30 seconds)\n"
                            "• Click 'Show Cause List' immediately\n\n"
                            "💡 TIP: Don't wait too long after entering CAPTCHA!"
                        )
                    else:
                        detailed_msg = f"Failed to fetch cause list.\n\n{error_msg}\n\nPlease check CAPTCHA and try again."
                    
                    messagebox.showerror("Error", detailed_msg)
                
            except Exception as e:
                self.log_message(f"Error: {str(e)}")
                self.update_status("Error occurred")
                print(f"\n❌ EXCEPTION: {str(e)}\n")
                import traceback
                traceback.print_exc()
                messagebox.showerror("Error", f"An error occurred: {str(e)}")
            
            finally:
                self.progress.stop()
                self.show_btn.config(state='normal')
                self.captcha_var.set('')
                self.load_captcha()  # Load new CAPTCHA
        
        threading.Thread(target=fetch_and_display, daemon=True).start()
    
    def display_results_window(self, court_name, date_str, list_type, html_content, soup):
        """Display cause list results in a new window"""
        # Create new top-level window
        result_window = tk.Toplevel(self.root)
        result_window.title(f"Cause List - {court_name}")
        result_window.geometry("1000x700")
        
        # Main frame
        main_frame = ttk.Frame(result_window, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header information
        header_frame = ttk.LabelFrame(main_frame, text="Details", padding="10")
        header_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(header_frame, text=f"Court: {court_name}", font=('Arial', 10, 'bold')).pack(anchor=tk.W)
        ttk.Label(header_frame, text=f"Date: {date_str}").pack(anchor=tk.W)
        ttk.Label(header_frame, text=f"Type: {list_type.upper()}").pack(anchor=tk.W)
        ttk.Label(header_frame, text=f"Fetched: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}").pack(anchor=tk.W)
        
        # Notebook for different views
        notebook = ttk.Notebook(main_frame)
        notebook.pack(fill=tk.BOTH, expand=True)
        
        # Tab 1: Table View (parsed data)
        table_frame = ttk.Frame(notebook)
        notebook.add(table_frame, text="📊 Table View")
        
        # Create scrollable text widget for table data
        table_scroll_y = ttk.Scrollbar(table_frame)
        table_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)
        
        table_scroll_x = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL)
        table_scroll_x.pack(side=tk.BOTTOM, fill=tk.X)
        
        table_text = tk.Text(table_frame, wrap=tk.NONE, 
                            yscrollcommand=table_scroll_y.set,
                            xscrollcommand=table_scroll_x.set,
                            font=('Courier New', 9))
        table_text.pack(fill=tk.BOTH, expand=True)
        
        table_scroll_y.config(command=table_text.yview)
        table_scroll_x.config(command=table_text.xview)
        
        # Extract and display table data
        tables = soup.find_all('table')
        if tables:
            table_text.insert(tk.END, "CAUSE LIST DATA\n")
            table_text.insert(tk.END, "="*100 + "\n\n")
            
            for table_idx, table in enumerate(tables, 1):
                if table_idx > 1:
                    table_text.insert(tk.END, "\n" + "-"*100 + "\n\n")
                
                rows = table.find_all('tr')
                for row_idx, row in enumerate(rows):
                    cells = row.find_all(['th', 'td'])
                    if cells:
                        row_data = ' | '.join(cell.get_text(strip=True) for cell in cells)
                        table_text.insert(tk.END, row_data + "\n")
                        
                        # Add separator after header row
                        if row_idx == 0:
                            table_text.insert(tk.END, "-"*100 + "\n")
        else:
            table_text.insert(tk.END, "No table data found in the cause list.\n")
        
        table_text.config(state='disabled')
        
        # Tab 2: Full Text View
        text_frame = ttk.Frame(notebook)
        notebook.add(text_frame, text="📝 Text View")
        
        text_scroll = ttk.Scrollbar(text_frame)
        text_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        full_text = tk.Text(text_frame, wrap=tk.WORD, yscrollcommand=text_scroll.set,
                           font=('Arial', 9))
        full_text.pack(fill=tk.BOTH, expand=True)
        text_scroll.config(command=full_text.yview)
        
        # Insert formatted text
        full_text.insert(tk.END, "="*80 + "\n")
        full_text.insert(tk.END, "eCourts Cause List\n")
        full_text.insert(tk.END, "="*80 + "\n\n")
        full_text.insert(tk.END, f"Court: {court_name}\n")
        full_text.insert(tk.END, f"Date: {date_str}\n")
        full_text.insert(tk.END, f"Type: {list_type.upper()}\n")
        full_text.insert(tk.END, f"Fetched: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        full_text.insert(tk.END, "="*80 + "\n\n")
        full_text.insert(tk.END, soup.get_text(separator='\n', strip=True))
        
        full_text.config(state='disabled')
        
        # Tab 3: HTML Source
        html_frame = ttk.Frame(notebook)
        notebook.add(html_frame, text="🌐 HTML Source")
        
        html_scroll = ttk.Scrollbar(html_frame)
        html_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        html_text = tk.Text(html_frame, wrap=tk.WORD, yscrollcommand=html_scroll.set,
                           font=('Courier New', 8))
        html_text.pack(fill=tk.BOTH, expand=True)
        html_scroll.config(command=html_text.yview)
        
        html_text.insert(tk.END, html_content)
        html_text.config(state='disabled')
        
        # Bottom button frame
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(10, 0))
        
        # Save buttons
        def save_html():
            filename = filedialog.asksaveasfilename(
                defaultextension=".html",
                filetypes=[("HTML files", "*.html"), ("All files", "*.*")],
                initialfile=f"{court_name.replace('/', '_')}_{date_str}_{list_type}.html"
            )
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write(html_content)
                messagebox.showinfo("Saved", f"HTML file saved:\n{filename}")
        
        def save_text():
            filename = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
                initialfile=f"{court_name.replace('/', '_')}_{date_str}_{list_type}.txt"
            )
            if filename:
                with open(filename, 'w', encoding='utf-8') as f:
                    f.write("="*80 + "\n")
                    f.write("eCourts Cause List\n")
                    f.write("="*80 + "\n\n")
                    f.write(f"Court: {court_name}\n")
                    f.write(f"Date: {date_str}\n")
                    f.write(f"Type: {list_type.upper()}\n")
                    f.write(f"Fetched: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write("="*80 + "\n\n")
                    f.write(soup.get_text(separator='\n', strip=True))
                messagebox.showinfo("Saved", f"Text file saved:\n{filename}")
        
        def save_json():
            filename = filedialog.asksaveasfilename(
                defaultextension=".json",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
                initialfile=f"{court_name.replace('/', '_')}_{date_str}_{list_type}.json"
            )
            if filename:
                json_data = {
                    'court': court_name,
                    'date': date_str,
                    'type': list_type,
                    'timestamp': datetime.now().strftime("%Y%m%d_%H%M%S"),
                    'html_content': html_content
                }
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(json_data, f, indent=2, ensure_ascii=False)
                messagebox.showinfo("Saved", f"JSON file saved:\n{filename}")
        
        ttk.Button(button_frame, text="💾 Save as HTML", command=save_html).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="💾 Save as Text", command=save_text).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="💾 Save as JSON", command=save_json).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Close", command=result_window.destroy).pack(side=tk.RIGHT, padx=5)
    
    def clear_form(self):
        """Clear all form fields"""
        self.state_combo.set('')
        self.district_combo.set('')
        self.complex_combo.set('')
        self.court_combo.set('')
        self.captcha_var.set('')
        self.date_var.set(datetime.now().strftime("%d-%m-%Y"))
        self.list_type_var.set("civil")
        self.bulk_download_var.set(False)
        self.captcha_label.config(image='', text="Click 'Load CAPTCHA' to fetch image")
        self.update_status("Form cleared")
        self.log_message("Form cleared")


def main():
    """Main entry point"""
    root = tk.Tk()
    app = ECourtsCauseListApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
