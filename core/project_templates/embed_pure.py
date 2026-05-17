from .base_template import ProjectTemplate


class EmbedPureTemplate(ProjectTemplate):
    name = "embed_pure"
    label = "Embed C pur"
    description = "Projet C embarque sans framework Arduino, avec Makefile"

    def get_structure(self):
        return {
            "dirs": ["src", "inc", "build"],
            "files": {
                "Makefile": """# Makefile minimal pour projet embed
CC = avr-gcc
MCU = atmega328p
F_CPU = 16000000UL

CFLAGS = -mmcu=$(MCU) -DF_CPU=$(F_CPU) -Os -Wall -Iinc
TARGET = firmware

SRCS = $(wildcard src/*.c)
OBJS = $(patsubst src/%.c, build/%.o, $(SRCS))

all: $(TARGET).hex

build/%.o: src/%.c
	@mkdir -p build
	$(CC) $(CFLAGS) -c $< -o $@

$(TARGET).elf: $(OBJS)
	$(CC) $(CFLAGS) -o $@ $^

$(TARGET).hex: $(TARGET).elf
	avr-objcopy -O ihex $< $@

flash: $(TARGET).hex
	avrdude -p $(MCU) -c arduino -P /dev/ttyUSB0 -U flash:w:$<

clean:
	rm -rf build $(TARGET).elf $(TARGET).hex

.PHONY: all clean flash
"""
            }
        }

    def get_prompt_template(self):
        return "templates/embed_pure_prompt.md"

    def get_file_patterns(self):
        return [".c", ".h"]

    def get_readme_sections(self):
        return [
            "## 🔧 Chaine de compilation",
            "- avr-gcc (toolchain AVR)",
            "- avrdude (pour le flash)",
            "- make",
            "",
            "## 📥 Compilation & flash",
            "```bash",
            "make        # Compilation",
            "make flash  # Flash sur la carte",
            "make clean  # Nettoyage",
            "```",
            "",
            "## ⚙️ Configuration",
            "Modifie le Makefile pour changer le MCU, la frequence ou le programmateur.",
        ]
