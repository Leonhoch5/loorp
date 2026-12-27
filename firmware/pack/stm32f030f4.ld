MEMORY { FLASH (rx) : ORIGIN = 0x08000000, LENGTH = 16K  RAM (rwx) : ORIGIN = 0x20000000, LENGTH = 4K }
_estack = 0x20001000;
ENTRY(Reset_Handler)
SECTIONS {
  .text : { KEEP(*(.vec)) *(.text*) *(.rodata*) . = ALIGN(4); } > FLASH
  _sidata = LOADADDR(.data);
  .data : { _sdata = .; *(.data*) . = ALIGN(4); _edata = .; } > RAM AT> FLASH
  .bss : { _sbss = .; *(.bss*) *(COMMON) . = ALIGN(4); _ebss = .; } > RAM
  ASSERT(_ebss + 1024 < _estack, "less than 1 KB left for the stack")
}
