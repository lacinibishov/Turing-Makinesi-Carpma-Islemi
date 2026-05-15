class TuringMachine:
    def __init__(self, tape_string, transitions, start_state, accept_state, reject_state):
        self.tape = list(tape_string) + ['_']
        self.head = 0
        self.state = start_state
        self.transitions = transitions
        self.accept_state = accept_state
        self.reject_state = reject_state
        self.step_count = 1

        with open("adim_adim_ciktilar.txt", "w", encoding="utf-8") as f:
            f.write("TURING MAKİNESİ SİMÜLASYON RAPORU\n")
            f.write("=================================\n\n")

    def print_current_status(self, read_sym, write_sym, direction, new_state):
        tape_display = "".join(
            f"[{char}]" if i == self.head else char 
            for i, char in enumerate(self.tape)
        )
        
       
        output_text = (
            f"--- Adım {self.step_count} ---\n"
            f"Mevcut Durum : {self.state}\n"
            f"Okunan Sembol: {read_sym}\n"
            f"Yazılan Sembol:{write_sym}\n"
            f"Kafa Hareketi: {'Sağ (R)' if direction == 'R' else 'Sol (L)'}\n"
            f"Bant İçeriği : {tape_display}\n"
        )
        
    
        print(output_text)
        
        with open("adim_adim_ciktilar.txt", "a", encoding="utf-8") as f:
            f.write(output_text + "\n")

    def step(self):
        if self.state == self.accept_state or self.state == self.reject_state:
            return False

        read_symbol = self.tape[self.head]
        action = self.transitions.get((self.state, read_symbol))

        if action is None:
            print(f"HATA: Geçiş bulunamadı! Durum: {self.state}, Okunan: {read_symbol}")
            self.state = self.reject_state
            return False

        new_state, write_symbol, direction = action

        self.print_current_status(read_symbol, write_symbol, direction, new_state)

        self.tape[self.head] = write_symbol
        self.state = new_state

        if direction == 'R':
            self.head += 1
            if self.head >= len(self.tape):
                self.tape.append('_')
        elif direction == 'L':
            self.head -= 1
            if self.head < 0:
                self.tape.insert(0, '_')
                self.head = 0

        self.step_count += 1
        return True

    def run(self):
        print("\nTURING MAKİNESİ BAŞLATILIYOR...\n")
        while self.step():
            pass
        
        print(f"Simülasyon Bitti. Son Durum: {self.state}")
        if self.state == self.accept_state:
            print("\nSonuç: KABUL (Accept)")
            self.calculate_and_print_result()
        else:
            print("\nSonuç: RED (Reject) - Hatalı işlem.")

    def calculate_and_print_result(self):
        tape_str = "".join(self.tape).replace('_', '')
        if '=' in tape_str:
            binary_result = tape_str.split('=')[1]
            binary_result = binary_result.lstrip('0') or '0'
            decimal_result = int(binary_result, 2)
            print(f"\n--- BEKLENEN ÇIKTI SAĞLANDI ---")
            print(f"Binary Sonuç: {binary_result}")
            print(f"Decimal Karşılığı: {decimal_result}")
            print("-------------------------------")
        else:
            print("\nSonuç hesaplanamadı.")


def build_transitions():
    t = {}
    def tr(state, read, next_state, write, move):
        t[(state, read)] = (next_state, write, move)

    symbols = ['0', '1', '*', '=', '_', 'x', 'y', 'c', 'd', 'r', 's']

    for sym in ['0', '1', '*']: tr('q_start', sym, 'q_start', sym, 'R')
    tr('q_start', '=', 'q_find_mul_bit', '=', 'L')
    tr('q_find_mul_bit', 'x', 'q_find_mul_bit', 'x', 'L')
    tr('q_find_mul_bit', 'y', 'q_find_mul_bit', 'y', 'L')
    tr('q_find_mul_bit', '0', 'q_find_star_for_shift', 'x', 'L') 
    tr('q_find_mul_bit', '1', 'q_find_star_for_add', 'y', 'L')   
    tr('q_find_mul_bit', '*', 'q_cleanup_left', '*', 'L') 

    for sym in ['0', '1', 'x', 'y']: tr('q_find_star_for_add', sym, 'q_find_star_for_add', sym, 'L')
    tr('q_find_star_for_add', '*', 'q_add_find_M_C0', '*', 'L')

    for carry in ['0', '1']:
        state = f'q_add_find_M_C{carry}'
        tr(state, 'c', state, 'c', 'L')
        tr(state, 'd', state, 'd', 'L')
        tr(state, '0', f'q_add_0_C{carry}_find_R', 'c', 'R')
        tr(state, '1', f'q_add_1_C{carry}_find_R', 'd', 'R')

    tr('q_add_find_M_C0', '_', 'q_restore_all', '_', 'R')
    tr('q_add_find_M_C1', '_', 'q_add_finish_C1', '_', 'R')

    for m_bit in ['0', '1']:
        for carry in ['0', '1']:
            state = f'q_add_{m_bit}_C{carry}_find_R'
            for sym in symbols:
                if sym != '_': tr(state, sym, state, sym, 'R')
            tr(state, '_', f'q_add_{m_bit}_C{carry}_exec', '_', 'L')

    for m in ['0', '1']:
        for c in ['0', '1']:
            st = f'q_add_{m}_C{c}_exec'
            tr(st, 'r', st, 'r', 'L')
            tr(st, 's', st, 's', 'L')
            val = int(m) + int(c)
            
            b0 = 's' if (val + 0) % 2 == 1 else 'r'
            c0 = '1' if (val + 0) >= 2 else '0'
            tr(st, '0', f'q_add_return_C{c0}', b0, 'L')
            
            b1 = 's' if (val + 1) % 2 == 1 else 'r'
            c1 = '1' if (val + 1) >= 2 else '0'
            tr(st, '1', f'q_add_return_C{c1}', b1, 'L')

    for carry in ['0', '1']:
        st = f'q_add_return_C{carry}'
        for sym in symbols:
            if sym != '*': tr(st, sym, st, sym, 'L')
        tr(st, '*', f'q_add_find_M_C{carry}', '*', 'L')

    st = 'q_add_finish_C1'
    for sym in symbols:
        if sym != '_': tr(st, sym, st, sym, 'R')
    tr(st, '_', 'q_add_finish_C1_exec', '_', 'L')
    tr('q_add_finish_C1_exec', 'r', 'q_add_finish_C1_exec', 'r', 'L')
    tr('q_add_finish_C1_exec', 's', 'q_add_finish_C1_exec', 's', 'L')
    tr('q_add_finish_C1_exec', '0', 'q_add_finish_C0_exec', 's', 'L') 
    tr('q_add_finish_C1_exec', '1', 'q_add_finish_C1_exec', 'r', 'L') 

    for sym in symbols:
        if sym != '_': tr('q_add_finish_C0_exec', sym, 'q_add_finish_C0_exec', sym, 'L')
    tr('q_add_finish_C0_exec', '_', 'q_restore_all', '_', 'R')

    for sym in ['0', '1', '*', '=', 'x', 'y']:
        tr('q_restore_all', sym, 'q_restore_all', sym, 'R')
    tr('q_restore_all', 'c', 'q_restore_all', '0', 'R')
    tr('q_restore_all', 'd', 'q_restore_all', '1', 'R')
    tr('q_restore_all', 'r', 'q_restore_all', '0', 'R')
    tr('q_restore_all', 's', 'q_restore_all', '1', 'R')
    tr('q_restore_all', '_', 'q_find_star_for_shift', '_', 'L')

    for sym in ['0', '1', 'x', 'y', '=']: 
        tr('q_find_star_for_shift', sym, 'q_find_star_for_shift', sym, 'L')
    tr('q_find_star_for_shift', '*', 'q_shift_align', '*', 'L')
    
    tr('q_shift_align', '0', 'q_shift_init', '0', 'R')
    tr('q_shift_align', '1', 'q_shift_init', '1', 'R')
    tr('q_shift_align', '_', 'q_shift_init', '_', 'R')
    tr('q_shift_init', '*', 'q_shift_carry_*', '0', 'R') 

    for carry in symbols:
        if carry == '_': continue
        st = f'q_shift_carry_{carry}'
        for sym in symbols:
            if sym != '_': tr(st, sym, f'q_shift_carry_{sym}', carry, 'R')
        tr(st, '_', 'q_shift_return', carry, 'L')

    for sym in symbols:
        if sym != '=': tr('q_shift_return', sym, 'q_shift_return', sym, 'L')
    tr('q_shift_return', '=', 'q_find_mul_bit', '=', 'L')

    for sym in symbols:
        if sym != '_': tr('q_cleanup_left', sym, 'q_cleanup_left', '_', 'L')
    tr('q_cleanup_left', '_', 'q_cleanup_right', '_', 'R')

    for sym in ['0', '1', '*', 'x', 'y', '_']:
        tr('q_cleanup_right', sym, 'q_cleanup_right', '_', 'R')
    tr('q_cleanup_right', '=', 'q_finalize_res', '=', 'R')

    tr('q_finalize_res', '0', 'q_finalize_res', '0', 'R')
    tr('q_finalize_res', '1', 'q_finalize_res', '1', 'R')
    tr('q_finalize_res', '_', 'q_accept', '_', 'L')

    return t

def validate_binary(num_str):
    return all(char in '01' for char in num_str)

def main():
    print("Turing Makinesi - Binary Çarpma (Shift & Add)")
    num1 = input("Birinci binary sayıyı girin (Multiplicand): ")
    num2 = input("İkinci binary sayıyı girin (Multiplier): ")

    if not validate_binary(num1) or not validate_binary(num2):
        print("Hata: Girdiler sadece 0 ve 1'den oluşmalıdır!")
        return

    pad_len = len(num1) + len(num2) + 2
    tape_input = f"{num1}*{num2}=" + ("0" * pad_len)
    
    print(f"Oluşturulan Başlangıç Bantı: {tape_input}")

    transitions = build_transitions()

    tm = TuringMachine(
        tape_string=tape_input,
        transitions=transitions,
        start_state='q_start',
        accept_state='q_accept',
        reject_state='q_reject'
    )
    
    tm.run()

if __name__ == "__main__":
    main()