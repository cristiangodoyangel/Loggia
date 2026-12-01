import type { ImageMetadata } from 'astro';
import cerveza from '../assets/cerveza.jpg';
import plato from '../assets/plato.jpg';
import coctel from '../assets/coctel.jpg';
import tabla from '../assets/tabla.jpg';
import burguer from '../assets/burguer.jpg';
import vino from '../assets/vino.jpg';
import destilados from '../assets/destilados.jpg';

export interface Producto {
  id: string;
  nombre: string;
  descripcion: string;
  imagen: ImageMetadata;
  alt: string;
}

export const productos: Producto[] = [
  {
    id: 'cervezas',
    nombre: 'Cervezas Artesanales',
    descripcion:
      'Selección de lagers, IPA y stout de cervecerías locales y nacionales, servidas a la temperatura justa.',
    imagen: cerveza,
    alt: 'Pinta de cerveza artesanal servida en Club Loggia',
  },
  {
    id: 'pizzas',
    nombre: 'Pizzas al Horno',
    descripcion:
      'Masa madre fermentada 48 horas, ingredientes frescos y horneado a la piedra. De la margarita clásica a propuestas de autor.',
    imagen: plato,
    alt: 'Pizza artesanal horneada a la piedra en Club Loggia',
  },
  {
    id: 'cocteles',
    nombre: 'Cócteles de Autor',
    descripcion:
      'Coctelería clásica y de autor con destilados premium, fruta fresca y técnicas de barra contemporáneas.',
    imagen: coctel,
    alt: 'Cóctel de autor preparado en la barra de Club Loggia',
  },
  {
    id: 'tablas',
    nombre: 'Tablas para Compartir',
    descripcion:
      'Tablas de quesos, embutidos y picoteos pensadas para disfrutar en grupo junto a tu bebida favorita.',
    imagen: tabla,
    alt: 'Tabla de quesos y embutidos para compartir',
  },
  {
    id: 'burgers',
    nombre: 'Burgers de la Casa',
    descripcion:
      'Hamburguesas de carne a la parrilla con pan brioche, quesos fundidos y salsas de elaboración propia.',
    imagen: burguer,
    alt: 'Hamburguesa artesanal con pan brioche en Club Loggia',
  },
  {
    id: 'vinos',
    nombre: 'Carta de Vinos',
    descripcion:
      'Vinos chilenos seleccionados, desde cepas emblemáticas hasta etiquetas de autor para maridar tu velada.',
    imagen: vino,
    alt: 'Copa de vino tinto de la carta de Club Loggia',
  },
  {
    id: 'destilados',
    nombre: 'Barra de Destilados',
    descripcion:
      'Whisky, gin, ron y pisco: una barra de destilados para los paladares más exigentes.',
    imagen: destilados,
    alt: 'Botellas de destilados premium en la barra de Club Loggia',
  },
];
