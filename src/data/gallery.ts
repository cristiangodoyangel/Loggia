import type { ImageMetadata } from 'astro';
import cerveza from '../assets/cerveza.jpg';
import plato from '../assets/plato.jpg';
import coctel from '../assets/coctel.jpg';
import tabla from '../assets/tabla.jpg';
import burguer from '../assets/burguer.jpg';
import vino from '../assets/vino.jpg';
import destilados from '../assets/destilados.jpg';

export interface GalleryItem {
  id: string;
  imagen: ImageMetadata;
  alt: string;
  titulo: string;
}

export const gallery: GalleryItem[] = [
  {
    id: 'cerveza',
    imagen: cerveza,
    alt: 'Pinta de cerveza artesanal recién servida',
    titulo: 'Pinta recién servida',
  },
  {
    id: 'pizza',
    imagen: plato,
    alt: 'Pizza artesanal al horno de piedra',
    titulo: 'Pizza al horno de piedra',
  },
  {
    id: 'coctel',
    imagen: coctel,
    alt: 'Cóctel de autor en copa',
    titulo: 'Coctelería de autor',
  },
  {
    id: 'tabla',
    imagen: tabla,
    alt: 'Tabla de picoteo para compartir',
    titulo: 'Tablas para compartir',
  },
  {
    id: 'sandwich',
    imagen: burguer,
    alt: 'Sándwich de la casa',
    titulo: 'Sándwiches de la casa',
  },
  {
    id: 'vino',
    imagen: vino,
    alt: 'Copa de vino tinto',
    titulo: 'Carta de vinos',
  },
  {
    id: 'destilados',
    imagen: destilados,
    alt: 'Botellas de destilados premium',
    titulo: 'Barra de destilados',
  },
];
