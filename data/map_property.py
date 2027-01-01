class MapProperty:
    DATA_SIZE = 33
    DATA_START = 0x2d8f00

    def __init__(self, rom, id):
        self.rom = rom

        self.set_id(id)
        self.read()

    def set_id(self, id):
        self.id = id
        self.data_start = self.DATA_START + self.id * self.DATA_SIZE

    def read(self):
        self.data = self.rom.get_bytes(self.data_start, self.DATA_SIZE)

        self.name_index = self.data[0]
        self.enable_random_encounters = (self.data[5] & 0x80) >> 7
        self.song = self.data[28]

    def set_layers(self, layer1, layer2 = 0, layer3 = 0):
        # the tilemaps a map is drawn from (0: none): ten bits each
        layers = layer1 | layer2 << 10 | layer3 << 20
        self.data[13 : 17] = layers.to_bytes(4, "little")

    def write(self):
        self.data[28] = self.song
        self.rom.set_bytes(self.data_start, self.data)

    def print(self):
        print(f"{self.id}: {self.enable_random_encounters}")
