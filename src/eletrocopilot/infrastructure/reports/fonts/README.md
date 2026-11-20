# Glifo de phi para o PDF de queda

`DejaVuSans-Phi.ttf` é um subconjunto de DejaVu Sans, contendo U+03C6 (φ).
A fonte é incorporada no PDF porque a Vera distribuída com ReportLab não cobre
o símbolo e a fonte padrão Symbol pode depender da substituição no leitor.
Os demais caracteres do documento usam Vera distribuída com ReportLab.

Origem: DejaVu Sans instalada no pacote Debian `fonts-dejavu-core`, arquivo
`DejaVuSans.ttf`. Projeto de origem: https://dejavu-fonts.github.io/.
A licença de redistribuição está em `LICENSE-DejaVu.txt`.

O subconjunto foi gerado localmente com FontTools 4.61.1, preservando os nomes e
metadados de licença (`subset.Options().name_IDs = ['*']`) e selecionando apenas
U+03C6. FontTools não é necessário para executar a aplicação nem gerar PDFs.
Este arquivo de fonte deve ser incluído no pacote Python junto com a licença.
