import os
import json
import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from ttkbootstrap import Style
from datetime import datetime

class MarmorariaApp:
    def __init__(self, root):
        self.root = root
        self.root.title("AMS - AM Marmoraria Square")

        self.style = Style(theme="darkly")
        
        default_font = ("Segoe UI", 11)
        self.style.configure(".", font=default_font)
        
        self.clients_dir = "clientes"
        self.archived_clients_dir = "clientes_arquivados"
        os.makedirs(self.clients_dir, exist_ok=True)
        os.makedirs(self.archived_clients_dir, exist_ok=True)

        self.root.geometry("1000x700")
        self.center_window()
        
        # Variáveis para armazenar o cliente e orçamento atualmente selecionados
        self.current_client_name = None
        self.current_budget_name = None
        self.current_archive_path = None
        
        # Inicializar variáveis de interface
        self.entries = {}
        self.notes_text = None
        self.clients_listbox = None
        self.clients_listbox_select = None
        self.budgets_listbox = None
        self.archived_clients_listbox = None
        self.years_listbox = None
        self.months_listbox = None
        self.result_label = None

        self.root.bind('<Escape>', lambda e: self.main_menu())

        self.main_menu()

    def center_window(self):
        """Centralizar a janela na tela."""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def clear_window(self):
        """Limpar todos os widgets da janela."""
        for widget in self.root.winfo_children():
            widget.destroy()
        # Limpar referências dos widgets
        self.entries = {}
        self.notes_text = None
        self.clients_listbox = None
        self.clients_listbox_select = None
        self.budgets_listbox = None
        self.archived_clients_listbox = None
        self.years_listbox = None
        self.months_listbox = None
        self.result_label = None

    def main_menu(self):
        """Tela principal do sistema com design melhorado."""
        self.clear_window()
        self.current_client_name = None
        self.current_budget_name = None
        self.current_archive_path = None
        
        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(expand=True, fill="both")
        
        title_frame = ttk.Frame(main_frame)
        title_frame.pack(pady=30)
        
        title = ttk.Label(
            title_frame,
            text="AMS",
            font=("Segoe UI", 24, "bold")
        )
        title.pack()
        
        subtitle = ttk.Label(
            title_frame,
            text="Sistema de Cálculos de Orçamentos",
            font=("Segoe UI", 14)
        )
        subtitle.pack(pady=10)

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(expand=True)
        
        btn_style = "primary-outline"
        btn_width = 35
        
        ttk.Button(
            button_frame,
            text="Novo Orçamento (F1)",
            command=self.new_calculation,
            bootstyle=btn_style,
            width=btn_width
        ).pack(pady=10)
        self.root.bind('<F1>', lambda e: self.new_calculation())

        ttk.Button(
            button_frame,
            text="Clientes Salvos (F2)",
            command=self.saved_clients,
            bootstyle=btn_style,
            width=btn_width
        ).pack(pady=10)
        self.root.bind('<F2>', lambda e: self.saved_clients())

        ttk.Button(
            button_frame,
            text="Novo Orçamento para Cliente Existente (F3)",
            command=self.select_client_for_new_budget,
            bootstyle=btn_style,
            width=btn_width
        ).pack(pady=10)
        self.root.bind('<F3>', lambda e: self.select_client_for_new_budget())

        ttk.Button(
            button_frame,
            text="Clientes Arquivados (F4)",
            command=self.archived_clients_menu,
            bootstyle=btn_style,
            width=btn_width
        ).pack(pady=10)
        self.root.bind('<F4>', lambda e: self.archived_clients_menu())

    def validate_decimal(self, value):
        """Validar entrada de números decimais (aceita vírgula ou ponto)."""
        if value == "":
            return True
        
        value = value.replace(',', '.')
        
        try:
            float(value)
            return True
        except ValueError:
            return False

    def convert_decimal(self, value):
        """Converter string decimal para float."""
        try:
            return float(value.replace(',', '.'))
        except (ValueError, AttributeError):
            return 0.0

    def new_calculation(self):
        """Tela de cálculo para um NOVO cliente e NOVO orçamento."""
        self.clear_window()
        self.current_client_name = None
        self.current_budget_name = None

        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(expand=True, fill="both")
        
        ttk.Label(
            main_frame,
            text="Novo Orçamento (Novo Cliente)",
            font=("Segoe UI", 20, "bold")
        ).pack(pady=20)

        form_frame = ttk.Frame(main_frame, padding="10")
        form_frame.pack(expand=True)
        form_frame.columnconfigure(1, weight=1)
        
        decimal_validation = self.root.register(self.validate_decimal)

        fields = [
            ("Nome do Cliente:", "client_name_entry", None),
            ("Nome do Orçamento:", "budget_name_entry", None),
            ("Nome do Segmento:", "segment_name_entry", None),
            ("Comprimento (m):", "length_entry", decimal_validation),
            ("Largura (m):", "width_entry", decimal_validation)
        ]

        self.entries = {}
        for i, (label_text, entry_name, validation) in enumerate(fields):
            ttk.Label(
                form_frame,
                text=label_text,
                font=("Segoe UI", 11)
            ).grid(row=i, column=0, sticky="e", padx=10, pady=8)
            
            entry = ttk.Entry(form_frame, width=40)
            if validation:
                entry.configure(validate="key", validatecommand=(validation, '%P'))
            entry.grid(row=i, column=1, sticky="ew", padx=10, pady=8)
            self.entries[entry_name] = entry
            
            entry.bind('<Return>', lambda e, row=i: self.focus_next_field(form_frame, row))

        # Adicionar campo de observações
        ttk.Label(
            form_frame,
            text="Observações:",
            font=("Segoe UI", 11)
        ).grid(row=len(fields), column=0, sticky="ne", padx=10, pady=8)
        
        self.notes_text = scrolledtext.ScrolledText(form_frame, width=40, height=4, font=("Segoe UI", 11))
        self.notes_text.grid(row=len(fields), column=1, sticky="ew", padx=10, pady=8)
        self.entries["notes_entry"] = self.notes_text

        # Define o foco inicial no primeiro campo
        if "client_name_entry" in self.entries:
            self.entries["client_name_entry"].focus_set()

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        ttk.Button(
            button_frame,
            text="Adicionar Segmento (F5)",
            command=self.save_segment,
            bootstyle="success",
            width=25
        ).pack(side="left", padx=5)
        self.root.bind('<F5>', lambda e: self.save_segment())

        ttk.Button(
            button_frame,
            text="Voltar (Esc)",
            command=self.main_menu,
            bootstyle="danger",
            width=25
        ).pack(side="left", padx=5)
        
        self.result_label = ttk.Label(main_frame, text="", font=("Segoe UI", 11))
        self.result_label.pack(pady=10)

    def new_calculation_for_existing_client(self):
        """Tela de cálculo para adicionar um NOVO orçamento a um cliente existente."""
        self.clear_window()

        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(expand=True, fill="both")
        
        ttk.Label(
            main_frame,
            text=f"Novo Orçamento para: {self.current_client_name}",
            font=("Segoe UI", 20, "bold")
        ).pack(pady=20)

        form_frame = ttk.Frame(main_frame, padding="10")
        form_frame.pack(expand=True)
        form_frame.columnconfigure(1, weight=1)
        
        decimal_validation = self.root.register(self.validate_decimal)

        fields = [
            ("Nome do Orçamento:", "budget_name_entry", None),
            ("Nome do Segmento:", "segment_name_entry", None),
            ("Comprimento (m):", "length_entry", decimal_validation),
            ("Largura (m):", "width_entry", decimal_validation)
        ]

        self.entries = {}
        for i, (label_text, entry_name, validation) in enumerate(fields):
            ttk.Label(
                form_frame,
                text=label_text,
                font=("Segoe UI", 11)
            ).grid(row=i, column=0, sticky="e", padx=10, pady=8)
            
            entry = ttk.Entry(form_frame, width=40)
            if validation:
                entry.configure(validate="key", validatecommand=(validation, '%P'))
            entry.grid(row=i, column=1, sticky="ew", padx=10, pady=8)
            self.entries[entry_name] = entry
            
            entry.bind('<Return>', lambda e, row=i: self.focus_next_field(form_frame, row))

        # Adicionar campo de observações
        ttk.Label(
            form_frame,
            text="Observações:",
            font=("Segoe UI", 11)
        ).grid(row=len(fields), column=0, sticky="ne", padx=10, pady=8)
        
        self.notes_text = scrolledtext.ScrolledText(form_frame, width=40, height=4, font=("Segoe UI", 11))
        self.notes_text.grid(row=len(fields), column=1, sticky="ew", padx=10, pady=8)
        self.entries["notes_entry"] = self.notes_text

        # Define o foco inicial no primeiro campo
        if "budget_name_entry" in self.entries:
            self.entries["budget_name_entry"].focus_set()

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        ttk.Button(
            button_frame,
            text="Adicionar Segmento (F5)",
            command=self.save_segment,
            bootstyle="success",
            width=25
        ).pack(side="left", padx=5)
        self.root.bind('<F5>', lambda e: self.save_segment())

        ttk.Button(
            button_frame,
            text="Voltar (Esc)",
            command=self.view_client_budgets,
            bootstyle="danger",
            width=25
        ).pack(side="left", padx=5)
        
        self.result_label = ttk.Label(main_frame, text="", font=("Segoe UI", 11))
        self.result_label.pack(pady=10)

    def focus_next_field(self, frame, current_row):
        """Navegar para o próximo campo com Enter."""
        num_fields_new_client = 5
        num_fields_existing_client = 4

        if self.current_client_name:
            total_fields = num_fields_existing_client
        else:
            total_fields = num_fields_new_client

        if current_row < total_fields - 1:
            next_widget = None
            try:
                for widget in frame.grid_slaves(row=current_row + 1, column=1):
                    next_widget = widget
                    break
            except tk.TclError:
                pass
            
            if next_widget and hasattr(next_widget, 'focus_set'):
                next_widget.focus_set()
        else:
            self.save_segment()

    def save_segment(self):
        """Salvar segmento dentro de um orçamento para um cliente."""
        try:
            client_name = self.current_client_name
            budget_name = None

            # Determina o nome do cliente e do orçamento com base na tela
            if not client_name:
                if "client_name_entry" in self.entries:
                    client_name = self.entries["client_name_entry"].get().strip()
                if "budget_name_entry" in self.entries:
                    budget_name = self.entries["budget_name_entry"].get().strip()
            else:
                if "budget_name_entry" in self.entries:
                    budget_name = self.entries["budget_name_entry"].get().strip()

            segment_name = ""
            length = 0.0
            width = 0.0
            notes = ""

            if "segment_name_entry" in self.entries:
                segment_name = self.entries["segment_name_entry"].get().strip()
            if "length_entry" in self.entries:
                length = self.convert_decimal(self.entries["length_entry"].get())
            if "width_entry" in self.entries:
                width = self.convert_decimal(self.entries["width_entry"].get())
            if self.notes_text:
                notes = self.notes_text.get("1.0", tk.END).strip()

            if not all([client_name, budget_name, segment_name]) or length <= 0 or width <= 0:
                messagebox.showerror("Erro", "Por favor, preencha todos os campos e garanta que as dimensões sejam maiores que zero.")
                return

            segment = {
                "name": segment_name,
                "length": length,
                "width": width
            }

            client_file = os.path.join(self.clients_dir, f"{client_name}.json")

            client_data = []
            if os.path.exists(client_file):
                try:
                    with open(client_file, "r", encoding='utf-8') as file:
                        client_data = json.load(file)
                except json.JSONDecodeError:
                    messagebox.showwarning("Aviso", f"O arquivo de cliente '{client_name}.json' está corrompido. Criando um novo arquivo.")
                    client_data = []
            
            # Encontra o orçamento existente ou cria um novo
            budget_found = False
            for budget in client_data:
                if budget.get("name") == budget_name:
                    budget["segments"].append(segment)
                    if notes:
                        budget["notes"] = notes
                    budget_found = True
                    break
            
            if not budget_found:
                new_budget = {
                    "name": budget_name,
                    "segments": [segment],
                    "notes": notes if notes else ""
                }
                client_data.append(new_budget)

            with open(client_file, "w", encoding='utf-8') as file:
                json.dump(client_data, file, indent=4, ensure_ascii=False)

            messagebox.showinfo("Sucesso", f"Segmento '{segment_name}' salvo no orçamento '{budget_name}' para o cliente '{client_name}'!")

            # Limpar campos de segmento após salvar
            if "segment_name_entry" in self.entries:
                self.entries["segment_name_entry"].delete(0, tk.END)
            if "length_entry" in self.entries:
                self.entries["length_entry"].delete(0, tk.END)
            if "width_entry" in self.entries:
                self.entries["width_entry"].delete(0, tk.END)
            if self.notes_text:
                self.notes_text.delete("1.0", tk.END)
            
            if "segment_name_entry" in self.entries:
                self.entries["segment_name_entry"].focus_set()

        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao salvar: {str(e)}")

    def saved_clients(self):
        """Tela de clientes salvos com interface melhorada."""
        self.clear_window()

        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(
            main_frame,
            text="Clientes Salvos",
            font=("Segoe UI", 20, "bold")
        ).pack(pady=20)

        list_frame = ttk.Frame(main_frame)
        list_frame.pack(expand=True, fill="both", padx=20)

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.clients_listbox = tk.Listbox(
            list_frame,
            height=15,
            width=50,
            font=("Segoe UI", 11),
            selectmode="single",
            yscrollcommand=scrollbar.set
        )
        self.clients_listbox.pack(expand=True, fill="both")
        scrollbar.config(command=self.clients_listbox.yview)

        self.clients_listbox.bind('<Double-Button-1>', lambda e: self.view_client_budgets())
        self.clients_listbox.bind('<Return>', lambda e: self.view_client_budgets())
        self.clients_listbox.bind('<Delete>', lambda e: self.delete_client())

        self.update_clients_listbox()

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        ttk.Button(
            button_frame,
            text="Ver Orçamentos (Enter)",
            command=self.view_client_budgets,
            bootstyle="primary",
            width=25
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Arquivar Cliente",
            command=self.archive_client,
            bootstyle="info",
            width=25
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Deletar Cliente (Del)",
            command=self.delete_client,
            bootstyle="danger",
            width=25
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Voltar (Esc)",
            command=self.main_menu,
            bootstyle="secondary",
            width=25
        ).pack(side="left", padx=5)

    def update_clients_listbox(self):
        """Atualizar a lista de clientes salvos."""
        if self.clients_listbox is None:
            return
        self.clients_listbox.delete(0, tk.END)
        try:
            client_files = sorted(os.listdir(self.clients_dir))
            for client_file in client_files:
                if client_file.endswith(".json"):
                    client_name = client_file[:-5]
                    self.clients_listbox.insert(tk.END, client_name)
        except OSError:
            pass

    def select_client_for_new_budget(self):
        """Tela para selecionar um cliente para adicionar um novo orçamento."""
        self.clear_window()

        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(
            main_frame,
            text="Selecionar Cliente para Novo Orçamento",
            font=("Segoe UI", 20, "bold")
        ).pack(pady=20)

        list_frame = ttk.Frame(main_frame)
        list_frame.pack(expand=True, fill="both", padx=20)

        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side="right", fill="y")

        self.clients_listbox_select = tk.Listbox(
            list_frame,
            height=15,
            width=50,
            font=("Segoe UI", 11),
            selectmode="single",
            yscrollcommand=scrollbar.set
        )
        self.clients_listbox_select.pack(expand=True, fill="both")
        scrollbar.config(command=self.clients_listbox_select.yview)

        self.update_clients_listbox_select()

        self.clients_listbox_select.bind('<Double-Button-1>', lambda e: self.proceed_to_new_budget_for_client())
        self.clients_listbox_select.bind('<Return>', lambda e: self.proceed_to_new_budget_for_client())

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        ttk.Button(
            button_frame,
            text="Prosseguir (Enter)",
            command=self.proceed_to_new_budget_for_client,
            bootstyle="primary",
            width=25
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Voltar (Esc)",
            command=self.main_menu,
            bootstyle="secondary",
            width=25
        ).pack(side="left", padx=5)

    def update_clients_listbox_select(self):
        """Atualiza a lista de clientes na tela de seleção de cliente."""
        if self.clients_listbox_select is None:
            return
        self.clients_listbox_select.delete(0, tk.END)
        try:
            client_files = sorted(os.listdir(self.clients_dir))
            for client_file in client_files:
                if client_file.endswith(".json"):
                    client_name = client_file[:-5]
                    self.clients_listbox_select.insert(tk.END, client_name)
        except OSError:
            pass

    def proceed_to_new_budget_for_client(self):
        """Define o cliente selecionado e avança para a tela de novo orçamento para cliente existente."""
        try:
            if self.clients_listbox_select and self.clients_listbox_select.curselection():
                selected_index = self.clients_listbox_select.curselection()[0]
                self.current_client_name = self.clients_listbox_select.get(selected_index)
                self.current_budget_name = None
                self.new_calculation_for_existing_client()
            else:
                messagebox.showwarning("Aviso", "Por favor, selecione um cliente.")
        except (IndexError, tk.TclError):
            messagebox.showwarning("Aviso", "Por favor, selecione um cliente.")

    def view_client_budgets(self):
        """Exibir a lista de orçamentos para o cliente selecionado."""
        try:
            client_name = None
            is_archived = False
            
            if hasattr(self, 'clients_listbox') and self.clients_listbox and self.clients_listbox.curselection():
                selected_index = self.clients_listbox.curselection()[0]
                client_name = self.clients_listbox.get(selected_index)
            elif self.current_client_name:
                client_name = self.current_client_name
            elif hasattr(self, 'archived_clients_listbox') and self.archived_clients_listbox and self.archived_clients_listbox.curselection():
                selected_index = self.archived_clients_listbox.curselection()[0]
                client_name = self.archived_clients_listbox.get(selected_index)
                is_archived = True
            else:
                messagebox.showwarning("Aviso", "Por favor, selecione um cliente.")
                return

            if client_name == "Nenhum cliente arquivado neste período.":
                messagebox.showwarning("Aviso", "Nenhum cliente disponível.")
                return

            self.current_client_name = client_name

            # Determine the correct path for the client file
            client_file = os.path.join(self.clients_dir, f"{client_name}.json")
            if not os.path.exists(client_file) and self.current_archive_path:
                client_file = os.path.join(self.current_archive_path, f"{client_name}.json")
                is_archived = True
            elif not os.path.exists(client_file):
                for root_dir, _, files in os.walk(self.archived_clients_dir):
                    if f"{client_name}.json" in files:
                        client_file = os.path.join(root_dir, f"{client_name}.json")
                        is_archived = True
                        break
                else:
                    messagebox.showerror("Erro", f"Arquivo do cliente '{client_name}' não encontrado.")
                    return

            budgets = []
            if os.path.exists(client_file):
                try:
                    with open(client_file, "r", encoding='utf-8') as file:
                        budgets = json.load(file)
                except json.JSONDecodeError:
                    messagebox.showerror("Erro", f"O arquivo de orçamentos do cliente '{client_name}' está corrompido.")
                    return

            self.clear_window()

            main_frame = ttk.Frame(self.root, padding="20")
            main_frame.pack(expand=True, fill="both")

            ttk.Label(
                main_frame,
                text=f"Orçamentos de: {client_name}",
                font=("Segoe UI", 20, "bold")
            ).pack(pady=20)

            list_frame = ttk.Frame(main_frame)
            list_frame.pack(expand=True, fill="both", padx=20)

            scrollbar = ttk.Scrollbar(list_frame)
            scrollbar.pack(side="right", fill="y")

            self.budgets_listbox = tk.Listbox(
                list_frame,
                height=15,
                width=50,
                font=("Segoe UI", 11),
                selectmode="single",
                yscrollcommand=scrollbar.set
            )
            self.budgets_listbox.pack(expand=True, fill="both")
            scrollbar.config(command=self.budgets_listbox.yview)

            if not budgets:
                self.budgets_listbox.insert(tk.END, "Nenhum orçamento encontrado para este cliente.")
            else:
                for budget in budgets:
                    self.budgets_listbox.insert(tk.END, budget.get("name", "Orçamento Sem Nome"))

            self.budgets_listbox.bind('<Double-Button-1>', lambda e: self.view_budget_table())
            self.budgets_listbox.bind('<Return>', lambda e: self.view_budget_table())
            
            button_frame = ttk.Frame(main_frame)
            button_frame.pack(pady=20)

            ttk.Button(
                button_frame,
                text="Ver Tabela do Orçamento (Enter)",
                command=self.view_budget_table,
                bootstyle="primary",
                width=30
            ).pack(side="left", padx=5)

            if not is_archived:
                ttk.Button(
                    button_frame,
                    text="Adicionar Novo Orçamento",
                    command=self.new_calculation_for_existing_client,
                    bootstyle="info",
                    width=30
                ).pack(side="left", padx=5)
                
                ttk.Button(
                    button_frame,
                    text="Deletar Orçamento (Del)",
                    command=self.delete_budget,
                    bootstyle="danger",
                    width=30
                ).pack(side="left", padx=5)
                self.budgets_listbox.bind('<Delete>', lambda e: self.delete_budget())
            else:
                ttk.Button(
                    button_frame,
                    text="Restaurar Cliente",
                    command=self.restore_client,
                    bootstyle="success",
                    width=30
                ).pack(side="left", padx=5)
                
            ttk.Button(
                button_frame,
                text="Voltar (Esc)",
                command=self.saved_clients if not is_archived else self.archived_clients_menu,
                bootstyle="secondary",
                width=30
            ).pack(side="left", padx=5)

        except (IndexError, tk.TclError):
            messagebox.showwarning("Aviso", "Por favor, selecione um cliente.")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar orçamentos: {str(e)}")

    def view_budget_table(self):
        """Exibir tabela de segmentos para um orçamento específico."""
        try:
            if not self.budgets_listbox or not self.budgets_listbox.curselection():
                messagebox.showwarning("Aviso", "Por favor, selecione um orçamento.")
                return
                
            selected_index = self.budgets_listbox.curselection()[0]
            budget_name = self.budgets_listbox.get(selected_index)
            
            if budget_name == "Nenhum orçamento encontrado para este cliente.":
                messagebox.showwarning("Aviso", "Não há orçamentos para visualizar.")
                return

            client_file_active = os.path.join(self.clients_dir, f"{self.current_client_name}.json")
            
            # Determine if the client is archived
            is_archived_client = False
            client_file = client_file_active
            if not os.path.exists(client_file_active) and self.current_archive_path:
                 client_file = os.path.join(self.current_archive_path, f"{self.current_client_name}.json")
                 is_archived_client = True
            elif not os.path.exists(client_file_active):
                for root_dir, _, files in os.walk(self.archived_clients_dir):
                    if f"{self.current_client_name}.json" in files:
                        client_file = os.path.join(root_dir, f"{self.current_client_name}.json")
                        is_archived_client = True
                        break

            budgets_data = []
            try:
                with open(client_file, "r", encoding='utf-8') as file:
                    budgets_data = json.load(file)
            except json.JSONDecodeError:
                messagebox.showerror("Erro", f"O arquivo de cliente '{self.current_client_name}.json' está corrompido.")
                return

            segments_to_display = []
            notes = ""
            for budget in budgets_data:
                if budget.get("name") == budget_name:
                    segments_to_display = budget.get("segments", [])
                    notes = budget.get("notes", "")
                    break

            if not segments_to_display:
                messagebox.showwarning("Aviso", "Nenhum segmento encontrado para este orçamento.")
                return

            self.clear_window()

            main_frame = ttk.Frame(self.root, padding="20")
            main_frame.pack(expand=True, fill="both")

            ttk.Label(
                main_frame,
                text=f"Tabela de Segmentos: {self.current_client_name} - {budget_name}",
                font=("Segoe UI", 20, "bold")
            ).pack(pady=20)

            # Frame para a tabela
            table_frame = ttk.Frame(main_frame)
            table_frame.pack(expand=True, fill="both", padx=20)

            columns = ("segment", "length", "width", "area")
            tree = ttk.Treeview(table_frame, columns=columns, show="headings")

            headers = {
                "segment": "Segmento",
                "length": "Comprimento (m)",
                "width": "Largura (m)",
                "area": "Área (m²)"
            }
            
            for col, header in headers.items():
                tree.heading(col, text=header)
                tree.column(col, anchor="center", width=150)

            total_length = total_width = total_area = 0
            for segment in segments_to_display:
                area = segment["length"] * segment["width"]
                total_length += segment["length"]
                total_width += segment["width"]
                total_area += area

                tree.insert("", "end", values=(
                    segment["name"],
                    f"{segment['length']:.2f}",
                    f"{segment['width']:.2f}",
                    f"{area:.2f}"
                ))

            tree.insert("", "end", values=(
                "TOTAL",
                f"{total_length:.2f}",
                f"{total_width:.2f}",
                f"{total_area:.2f}"
            ), tags=("total",))

            tree.tag_configure("total", font=("Segoe UI", 11, "bold"))
            
            v_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=tree.yview)
            h_scrollbar = ttk.Scrollbar(table_frame, orient="horizontal", command=tree.xview)
            tree.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

            v_scrollbar.pack(side="right", fill="y")
            h_scrollbar.pack(side="bottom", fill="x")
            tree.pack(expand=True, fill="both")

            # Adiciona frame para as observações
            if notes:
                notes_frame = ttk.LabelFrame(main_frame, text="Observações", padding="10")
                notes_frame.pack(fill="x", padx=20, pady=10)
                
                notes_text = scrolledtext.ScrolledText(notes_frame, width=60, height=4, font=("Segoe UI", 11))
                notes_text.insert(tk.END, notes)
                notes_text.configure(state="disabled")
                notes_text.pack(expand=True, fill="both")

            button_frame = ttk.Frame(main_frame)
            button_frame.pack(pady=20)

            ttk.Button(
                button_frame,
                text="Voltar (Esc)",
                command=self.view_client_budgets,
                bootstyle="secondary",
                width=20
            ).pack(pady=20)

        except (IndexError, tk.TclError):
            messagebox.showwarning("Aviso", "Por favor, selecione um orçamento.")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao exibir tabela: {str(e)}")

    def delete_client(self):
        """Deletar cliente com confirmação."""
        try:
            if not self.clients_listbox or not self.clients_listbox.curselection():
                messagebox.showwarning("Aviso", "Por favor, selecione um cliente.")
                return
                
            selected_index = self.clients_listbox.curselection()[0]
            client_name = self.clients_listbox.get(selected_index)

            confirm = messagebox.askyesno("Confirmar", f"Tem certeza que deseja deletar o cliente '{client_name}' e todos os seus orçamentos? Esta ação é irreversível.")
            if confirm:
                client_file = os.path.join(self.clients_dir, f"{client_name}.json")
                if os.path.exists(client_file):
                    os.remove(client_file)
                    self.update_clients_listbox()
                    messagebox.showinfo("Sucesso", f"Cliente '{client_name}' deletado com sucesso!")
                else:
                    messagebox.showwarning("Aviso", "Arquivo de cliente não encontrado.")
        except (IndexError, tk.TclError):
            messagebox.showwarning("Aviso", "Por favor, selecione um cliente.")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao deletar cliente: {str(e)}")

    def delete_budget(self):
        """Deletar um orçamento específico de um cliente."""
        try:
            if not self.budgets_listbox or not self.budgets_listbox.curselection():
                messagebox.showwarning("Aviso", "Por favor, selecione um orçamento.")
                return
                
            selected_index = self.budgets_listbox.curselection()[0]
            budget_name_to_delete = self.budgets_listbox.get(selected_index)

            if budget_name_to_delete == "Nenhum orçamento encontrado para este cliente.":
                messagebox.showwarning("Aviso", "Não há orçamentos para deletar.")
                return

            confirm = messagebox.askyesno("Confirmar", f"Tem certeza que deseja deletar o orçamento '{budget_name_to_delete}' do cliente '{self.current_client_name}'?")
            if confirm:
                client_file = os.path.join(self.clients_dir, f"{self.current_client_name}.json")
                
                budgets_data = []
                if os.path.exists(client_file):
                    try:
                        with open(client_file, "r", encoding='utf-8') as file:
                            budgets_data = json.load(file)
                    except json.JSONDecodeError:
                        messagebox.showerror("Erro", f"O arquivo de orçamentos do cliente '{self.current_client_name}' está corrompido.")
                        return

                # Remove o orçamento da lista
                updated_budgets = [budget for budget in budgets_data if budget.get("name") != budget_name_to_delete]

                with open(client_file, "w", encoding='utf-8') as file:
                    json.dump(updated_budgets, file, indent=4, ensure_ascii=False)
                
                messagebox.showinfo("Sucesso", f"Orçamento '{budget_name_to_delete}' deletado com sucesso!")
                self.view_client_budgets()
        except (IndexError, tk.TclError):
            messagebox.showwarning("Aviso", "Por favor, selecione um orçamento.")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao deletar orçamento: {str(e)}")

    # --- New Archiving Features ---
    def archive_client(self):
        """Archives a selected client to a month/year folder."""
        try:
            if not self.clients_listbox or not self.clients_listbox.curselection():
                messagebox.showwarning("Aviso", "Por favor, selecione um cliente para arquivar.")
                return
                
            selected_index = self.clients_listbox.curselection()[0]
            client_name = self.clients_listbox.get(selected_index)

            confirm = messagebox.askyesno("Confirmar Arquivamento", 
                                        f"Tem certeza que deseja arquivar o cliente '{client_name}'? "
                                        "Ele será movido para uma pasta de arquivos e não aparecerá mais nesta lista.")
            if confirm:
                current_client_file = os.path.join(self.clients_dir, f"{client_name}.json")
                
                if not os.path.exists(current_client_file):
                    messagebox.showwarning("Aviso", "Arquivo de cliente não encontrado para arquivamento.")
                    return

                # Create archive path (YYYY/MM)
                now = datetime.now()
                year_folder = os.path.join(self.archived_clients_dir, str(now.year))
                month_folder = os.path.join(year_folder, f"{now.month:02d}")
                
                os.makedirs(month_folder, exist_ok=True)
                
                archived_client_file = os.path.join(month_folder, f"{client_name}.json")
                
                os.rename(current_client_file, archived_client_file)
                self.update_clients_listbox()
                messagebox.showinfo("Sucesso", f"Cliente '{client_name}' arquivado com sucesso para {now.month:02d}/{now.year}!")

        except (IndexError, tk.TclError):
            messagebox.showwarning("Aviso", "Por favor, selecione um cliente para arquivar.")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao arquivar cliente: {str(e)}")

    def archived_clients_menu(self):
        """Displays the menu for navigating archived clients by year and month."""
        self.clear_window()
        self.current_client_name = None
        self.current_budget_name = None
        self.current_archive_path = None

        main_frame = ttk.Frame(self.root, padding="20")
        main_frame.pack(expand=True, fill="both")

        ttk.Label(
            main_frame,
            text="Clientes Arquivados",
            font=("Segoe UI", 20, "bold")
        ).pack(pady=20)

        # Display years
        years_frame = ttk.LabelFrame(main_frame, text="Selecione o Ano", padding="10")
        years_frame.pack(pady=10, fill="x", padx=20)

        self.years_listbox = tk.Listbox(years_frame, height=5, font=("Segoe UI", 11), selectmode="single")
        self.years_listbox.pack(expand=True, fill="both")
        
        try:
            years = sorted([d for d in os.listdir(self.archived_clients_dir) 
                          if os.path.isdir(os.path.join(self.archived_clients_dir, d))], reverse=True)
            for year in years:
                self.years_listbox.insert(tk.END, year)
        except OSError:
            pass
        
        self.years_listbox.bind('<Double-Button-1>', lambda e: self.show_archived_months())
        self.years_listbox.bind('<Return>', lambda e: self.show_archived_months())

        button_frame = ttk.Frame(main_frame)
        button_frame.pack(pady=20)

        ttk.Button(
            button_frame,
            text="Ver Meses (Enter)",
            command=self.show_archived_months,
            bootstyle="primary",
            width=20
        ).pack(side="left", padx=5)

        ttk.Button(
            button_frame,
            text="Voltar (Esc)",
            command=self.main_menu,
            bootstyle="secondary",
            width=20
        ).pack(side="left", padx=5)

    def show_archived_months(self):
        """Displays the months for a selected archived year."""
        try:
            if not self.years_listbox or not self.years_listbox.curselection():
                messagebox.showwarning("Aviso", "Por favor, selecione um ano.")
                return
                
            selected_year = self.years_listbox.get(self.years_listbox.curselection()[0])
            self.current_archive_path = os.path.join(self.archived_clients_dir, selected_year)

            self.clear_window()

            main_frame = ttk.Frame(self.root, padding="20")
            main_frame.pack(expand=True, fill="both")

            ttk.Label(
                main_frame,
                text=f"Clientes Arquivados - {selected_year}",
                font=("Segoe UI", 20, "bold")
            ).pack(pady=20)

            months_frame = ttk.LabelFrame(main_frame, text="Selecione o Mês", padding="10")
            months_frame.pack(pady=10, fill="x", padx=20)

            self.months_listbox = tk.Listbox(months_frame, height=5, font=("Segoe UI", 11), selectmode="single")
            self.months_listbox.pack(expand=True, fill="both")

            try:
                months_numeric = sorted([int(d) for d in os.listdir(self.current_archive_path) 
                                       if os.path.isdir(os.path.join(self.current_archive_path, d))])
                
                month_names = {
                    1: "Janeiro", 2: "Fevereiro", 3: "Março", 4: "Abril", 
                    5: "Maio", 6: "Junho", 7: "Julho", 8: "Agosto", 
                    9: "Setembro", 10: "Outubro", 11: "Novembro", 12: "Dezembro"
                }

                for month_num in months_numeric:
                    self.months_listbox.insert(tk.END, f"{month_num:02d} - {month_names.get(month_num, 'Mês Desconhecido')}")
            except (OSError, ValueError):
                pass
            
            self.months_listbox.bind('<Double-Button-1>', lambda e: self.show_archived_clients_list())
            self.months_listbox.bind('<Return>', lambda e: self.show_archived_clients_list())

            button_frame = ttk.Frame(main_frame)
            button_frame.pack(pady=20)

            ttk.Button(
                button_frame,
                text="Ver Clientes (Enter)",
                command=self.show_archived_clients_list,
                bootstyle="primary",
                width=20
            ).pack(side="left", padx=5)

            ttk.Button(
                button_frame,
                text="Voltar (Esc)",
                command=self.archived_clients_menu,
                bootstyle="secondary",
                width=20
            ).pack(side="left", padx=5)

        except (IndexError, tk.TclError):
            messagebox.showwarning("Aviso", "Por favor, selecione um ano.")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar meses arquivados: {str(e)}")

    def show_archived_clients_list(self):
        """Displays the list of clients for a selected archived month/year."""
        try:
            if not self.months_listbox or not self.months_listbox.curselection():
                messagebox.showwarning("Aviso", "Por favor, selecione um mês.")
                return
                
            selected_month_str = self.months_listbox.get(self.months_listbox.curselection()[0])
            selected_month = selected_month_str.split(' ')[0]  # Get just the numeric part
            
            self.current_archive_path = os.path.join(self.current_archive_path, selected_month)

            self.clear_window()

            main_frame = ttk.Frame(self.root, padding="20")
            main_frame.pack(expand=True, fill="both")

            ttk.Label(
                main_frame,
                text=f"Clientes Arquivados: {selected_month_str} de {os.path.basename(os.path.dirname(self.current_archive_path))}",
                font=("Segoe UI", 20, "bold")
            ).pack(pady=20)

            list_frame = ttk.Frame(main_frame)
            list_frame.pack(expand=True, fill="both", padx=20)

            scrollbar = ttk.Scrollbar(list_frame)
            scrollbar.pack(side="right", fill="y")

            self.archived_clients_listbox = tk.Listbox(
                list_frame,
                height=15,
                width=50,
                font=("Segoe UI", 11),
                selectmode="single",
                yscrollcommand=scrollbar.set
            )
            self.archived_clients_listbox.pack(expand=True, fill="both")
            scrollbar.config(command=self.archived_clients_listbox.yview)

            try:
                archived_client_files = sorted(os.listdir(self.current_archive_path))
                for client_file in archived_client_files:
                    if client_file.endswith(".json"):
                        client_name = client_file[:-5]
                        self.archived_clients_listbox.insert(tk.END, client_name)

                if not archived_client_files:
                    self.archived_clients_listbox.insert(tk.END, "Nenhum cliente arquivado neste período.")
            except OSError:
                self.archived_clients_listbox.insert(tk.END, "Erro ao carregar clientes arquivados.")

            self.archived_clients_listbox.bind('<Double-Button-1>', lambda e: self.view_client_budgets())
            self.archived_clients_listbox.bind('<Return>', lambda e: self.view_client_budgets())

            button_frame = ttk.Frame(main_frame)
            button_frame.pack(pady=20)

            ttk.Button(
                button_frame,
                text="Ver Orçamentos (Enter)",
                command=self.view_client_budgets,
                bootstyle="primary",
                width=25
            ).pack(side="left", padx=5)

            ttk.Button(
                button_frame,
                text="Voltar (Esc)",
                command=self.show_archived_months,
                bootstyle="secondary",
                width=25
            ).pack(side="left", padx=5)

        except (IndexError, tk.TclError):
            messagebox.showwarning("Aviso", "Por favor, selecione um mês.")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao carregar clientes arquivados: {str(e)}")

    def restore_client(self):
        """Restores a client from the archive to the active clients directory."""
        try:
            if not self.current_client_name:
                messagebox.showwarning("Aviso", "Nenhum cliente selecionado para restauração.")
                return
                
            confirm = messagebox.askyesno("Confirmar Restauração", 
                                        f"Tem certeza que deseja restaurar o cliente '{self.current_client_name}' para a lista de clientes ativos?")
            if confirm:
                archived_client_file = os.path.join(self.current_archive_path, f"{self.current_client_name}.json")
                active_client_file = os.path.join(self.clients_dir, f"{self.current_client_name}.json")

                if not os.path.exists(archived_client_file):
                    messagebox.showwarning("Aviso", "Arquivo de cliente arquivado não encontrado para restauração.")
                    return
                
                # Check if client already exists in active directory
                if os.path.exists(active_client_file):
                    overwrite = messagebox.askyesno("Cliente Já Existe", 
                                                  f"O cliente '{self.current_client_name}' já existe na lista ativa. Deseja sobrescrever?")
                    if not overwrite:
                        return
                
                os.rename(archived_client_file, active_client_file)
                
                # Clean up empty archive directories
                try:
                    current_month_dir = os.path.dirname(archived_client_file)
                    current_year_dir = os.path.dirname(current_month_dir)

                    if not os.listdir(current_month_dir):  # If month directory is empty
                        os.rmdir(current_month_dir)
                    if (not os.listdir(current_year_dir) and 
                        current_year_dir != self.archived_clients_dir):  # If year directory is empty
                        os.rmdir(current_year_dir)
                except OSError:
                    pass  # Ignore errors when cleaning up directories

                messagebox.showinfo("Sucesso", f"Cliente '{self.current_client_name}' restaurado com sucesso!")
                self.saved_clients()  # Go back to the active clients list
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao restaurar cliente: {str(e)}")


if __name__ == "__main__":
    root = tk.Tk()
    app = MarmorariaApp(root)
    root.mainloop()
