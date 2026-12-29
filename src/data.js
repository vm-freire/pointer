// Tudo o que a Pointer pode querer trocar fica aqui.
export const CASA = {
  nome: 'Hamburgueria e Choperia Pointer',
  zap: '5543996550272', zapTxt: '(43) 99655-0272',
  insta: 'https://www.instagram.com/hamburgueriachoperiapointer/',
  rua: 'Rua Mato Grosso, 112', cidade: 'Centro, Rosário do Ivaí, PR',
  lat: -24.2556663, lng: -51.2505983,
  chopp: 'Chopp', // vira "Chopp Brahma" quando o distribuidor autorizar
};
export const LANCHES = [
  { id: 'tradicional', nome: 'Tradicional', fundo: '#F6E2B8', letra: '#E8681A', texto: '#1A1512', nota: 'Pão, carne e cheddar. Nada pra esconder.' },
  { id: 'classico', nome: 'Clássico', fundo: '#E8681A', letra: '#F8E7C4', texto: '#1A1512', nota: 'Queijo prato, salada fresca e picles agridoce.' },
  { id: 'bacon', nome: 'Bacon', fundo: '#741A0A', letra: '#F5A21B', texto: '#F8E7C4', nota: 'Bacon crocante em cima, cebola caramelizada embaixo.' },
  { id: 'saladbacon', nome: 'Salad Bacon', fundo: '#F3A629', letra: '#741A0A', texto: '#1A1512', nota: 'O Clássico e o Bacon no mesmo pão.' },
  { id: 'double', nome: 'Double', fundo: '#17120F', letra: '#E8681A', texto: '#F8E7C4', nota: 'Duas carnes de 170 g. Queijo e bacon em dobro.' },
  { id: 'chicken', nome: 'Chicken', fundo: '#BF2410', letra: '#F8E7C4', texto: '#F8E7C4', nota: 'Frango empanado de 170 g, crocante por fora.' },
  { id: 'piscina', nome: 'Piscina de Cheddar', a: 1, fundo: '#E8681A', letra: '#FFD27A', texto: '#1A1512', nota: 'O lanche mergulha. A batata vai junto.' },
];
export const NOMES = {
  pao_base: 'pão brioche na manteiga', maionese: 'maionese da casa', carne: 'hambúrguer 170 g', carne2: 'mais um hambúrguer 170 g',
  cheddar: 'cheddar', prato: 'queijo prato', prato2: 'mais queijo prato', bacon: 'bacon crocante', bacon2: 'mais bacon', alface: 'alface', tomate: 'tomate',
  cebola: 'cebola roxa', picles: 'picles agridoce', molho: 'molho especial', cebola_car: 'cebola caramelizada', barbecue: 'barbecue',
  frango: 'frango empanado 170 g', pao_cima: 'pão brioche', piscina: 'piscina de cheddar', farofa: 'farofa de bacon', batata: 'batata crinkle 170 g',
};
export const PORCOES = ['Batata com cheddar e bacon', 'Bolinho de costela defumada', 'Bolinho de carne seca', 'Isca de tilápia', 'Calabresa acebolada', 'Mandioca frita', 'Raquete de frango', 'Picanha'];
// [abre, fecha] em horas; 24 = meia-noite. 0 = domingo
export const HORAS = { 0: [15, 22], 1: [8, 18], 2: [8, 18], 3: [8, 22], 4: [8, 22], 5: [8, 22.5], 6: [18, 23] };
export const ESPECIAIS = { '2026-12-28': [8, 22.5], '2026-12-29': [8, 22.5], '2026-12-30': [9, 22.5], '2026-12-31': null, '2027-01-01': [18, 24], '2027-01-02': [18, 24], '2027-01-03': [18, 23] };
export const zap = (t) => `https://wa.me/${CASA.zap}?text=${encodeURIComponent(t)}`;
