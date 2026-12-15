# Fotos dos jogadores do BF Manager

O catálogo desta pasta usa os identificadores internos do BF Manager. Cada pacote ZIP reúne até 256 posições de jogador. A versão 1 contém 58.750 retratos em 15.920 imagens WebP. Os arquivos de imagem são os mesmos do pacote original. Cada imagem reúne até quatro retratos.

O arquivo `catalog.json` informa o tamanho e o SHA-256 de cada pacote. O aplicativo lê os pacotes sob demanda e mantém uma cópia local limitada. Os nomes dos pacotes vão de `000.zip` a `248.zip`.

Para localizar um retrato de identificador inteiro `id`, o pacote é `floor(id / 256)`. O nome da imagem é formado por `floor(id / 64)`, um hífen, `4 * floor((id % 64) / 16) + floor((id % 8) / 2)` e a extensão `.webp`. A coluna é `id % 2` e a linha é `floor(id / 8) % 2`, contando a partir de zero.
