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
    nombre: 'Cervezas de Barril',
    descripcion:
      'Schops de 500cc y 1L en variedades Blondie, IPA, Kolsh, Lily y Milky Stout, más cheladas y promos de barra.',
    imagen: cerveza,
    alt: 'Schop de cerveza artesanal servida en Club Loggia',
  },
  {
    id: 'pizzas',
    nombre: 'Pizzas al Horno',
    descripcion:
      'Nueve pizzas de masa madre: Cabra Loca, Chilencis, IPA que Pica, Margaretii y más.',
    imagen: plato,
    alt: 'Pizza artesanal horneada a la piedra en Club Loggia',
  },
  {
    id: 'sandwiches',
    nombre: 'Sándwiches',
    descripcion:
      'Sándwiches y burgers de la casa: Casi Gringa, Italiani, Chacarebrio, La Trini y opciones de temporada.',
    imagen: burguer,
    alt: 'Sándwich de la casa en Club Loggia',
  },
  {
    id: 'picoteos',
    nombre: 'Picoteos y Tablas',
    descripcion:
      'Papas rústicas, quesadillas, mix de empanadas y picoteos pensados para compartir.',
    imagen: tabla,
    alt: 'Tabla de picoteo para compartir en Club Loggia',
  },
  {
    id: 'cocteles',
    nombre: 'Coctelería y Barra',
    descripcion:
      'Clásicos, de autor y mocktails: Pisco Sour, Negroni, Elqui Real, Rubí y más.',
    imagen: coctel,
    alt: 'Cóctel de autor preparado en la barra de Club Loggia',
  },
  {
    id: 'destilados',
    nombre: 'Destilados',
    descripcion:
      'Piscos, gin, ron, vodka y whisky: Alto del Carmen, Tanqueray, Jack Daniel’s y más.',
    imagen: destilados,
    alt: 'Botellas de destilados premium en la barra de Club Loggia',
  },
  {
    id: 'vinos',
    nombre: 'Vinos',
    descripcion:
      'Tintos, blancos y espumantes seleccionados para maridar tu velada.',
    imagen: vino,
    alt: 'Copa de vino de la carta de Club Loggia',
  },
];
