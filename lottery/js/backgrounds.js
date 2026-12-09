/* 背景圖清單：投影舞台與控制台共用。新增背景只要在這裡加一行，並放進 img/bg/。 */
(function (global) {
  'use strict';

  const BG_IMAGES = [
    { id: 'none', label: '無（使用畫面風格預設）', file: '', credit: '' },
    { id: 'snowflakes', label: '飄雪紋（自製）', file: 'img/bg/snowflakes.svg', credit: '本專案自製向量圖，無版權問題。' },
    { id: 'ornaments', label: '彩球紋（自製）', file: 'img/bg/ornaments.svg', credit: '本專案自製向量圖，無版權問題。' },
    { id: 'candy', label: '糖果條紋（自製）', file: 'img/bg/candy-stripes.svg', credit: '本專案自製向量圖，無版權問題。' },
    { id: 'night-tree', label: '星夜聖誕樹（自製）', file: 'img/bg/night-tree.svg', credit: '本專案自製向量圖，無版權問題。' },
    { id: 'bokeh', label: '聖誕燈光斑（照片）', file: 'img/xmas-bokeh.jpg', credit: 'Wikimedia Commons，CC0（Unsplash 捐贈），無需標註出處。' },
    { id: 'street', label: '街道燈飾（照片）', file: 'img/bg/street-lights.jpg', credit: 'Wikimedia Commons，CC0，攝影 Pierre Blache。' },
    { id: 'village', label: '雪景聖誕村（照片）', file: 'img/bg/village-snow.jpg', credit: 'Wikimedia Commons，CC0，攝影 Bim24。' },
    { id: 'winter', label: '冬季燈光（照片）', file: 'img/bg/winter-lights.jpg', credit: 'Wikimedia Commons，CC BY 2.0，攝影 Tony Webster（Portland, US）。使用時請標示出處。' },
    { id: 'cny-plum', label: '春日梅花枝（照片・CC0）', file: 'img/bg/cny-plum.jpg', credit: 'Wikimedia Commons，CC0；梅花盛開，攝影 Gerda Arendt。中央已留白。' },
    { id: 'cny-orchard', label: '春日花園（照片・CC0）', file: 'img/bg/cny-orchard.jpg', credit: 'Wikimedia Commons，CC0；荷蘭花園，攝影 Cultureel Gelderland。中央已留白。' },
    { id: 'cny-satin', label: '暖金緞紋（照片・CC0）', file: 'img/bg/cny-satin.jpg', credit: 'Poly Haven／Wikimedia Commons，CC0；緞面織物，攝影 colormass。中央已留白。' },
    { id: 'pattern-dots', label: '極淡點陣紙紋（Pixabay＋自製）', file: 'img/bg/pattern-dots.jpg', credit: '底圖 Pixabay Content License（免標註）手工紙；點陣為本專案自製。中央留白。' },
    { id: 'pattern-washi', label: '和紙纖維（Pixabay）', file: 'img/bg/pattern-washi.jpg', credit: 'Pixabay Content License（免標註）；手工紙纖維特寫，中央留白。' },
    { id: 'pattern-watercolor', label: '水彩暈染（Pixabay）', file: 'img/bg/pattern-watercolor.jpg', credit: 'Pixabay Content License（免標註）；柔和水彩紙紋，中央留白。' },
    { id: 'pinstripe', label: '商務細直條（自製）', file: 'img/bg/pattern-pinstripe.svg', credit: '本專案自製向量圖，無版權問題；襯衫細直條紋，正式場合適用。' },
    { id: 'bars', label: '暖沙斜細紋（自製）', file: 'img/bg/pattern-bars.svg', credit: '本專案自製向量圖，無版權問題；中性暖色斜紋。' },
    { id: 'grid', label: '淡藍格線（自製）', file: 'img/bg/pattern-grid.svg', credit: '本專案自製向量圖，無版權問題；簡報／科技感。' },
    { id: 'dotgrid', label: '米色圓點陣（自製）', file: 'img/bg/pattern-dotgrid.svg', credit: '本專案自製向量圖，無版權問題；極簡點陣。' },
    { id: 'chevron', label: '山形紋（自製）', file: 'img/bg/pattern-chevron.svg', credit: '本專案自製向量圖，無版權問題。' },
    { id: 'triangles', label: '三角幾何（自製）', file: 'img/bg/pattern-triangles.svg', credit: '本專案自製向量圖，無版權問題。' },
    { id: 'argyle', label: '菱形格紋（自製）', file: 'img/bg/pattern-argyle.svg', credit: '本專案自製向量圖，無版權問題。' },
    { id: 'confetti', label: '幾何彩屑（自製）', file: 'img/bg/pattern-confetti.svg', credit: '本專案自製向量圖，無版權問題；慶祝感但不過亂。' },
    { id: 'sunburst', label: '放射光芒（自製）', file: 'img/bg/pattern-sunburst.svg', credit: '本專案自製向量圖，無版權問題；舞臺燈感，中央大面積留白。' },
    { id: 'stars', label: '派對星點（自製）', file: 'img/bg/pattern-stars.svg', credit: '本專案自製向量圖，無版權問題；低對比星芒，中央留白。' },
    { id: 'streamers', label: '彩帶流線（自製）', file: 'img/bg/pattern-streamers.svg', credit: '本專案自製向量圖，無版權問題；低對比彩帶，中央留白。' },
    { id: 'sparkler', label: '仙女棒火花（自製）', file: 'img/bg/pattern-sparkler.svg', credit: '本專案自製向量圖，無版權問題；低對比火花，中央留白。' },
    { id: 'disco', label: '舞池光點（自製）', file: 'img/bg/pattern-disco.svg', credit: '本專案自製向量圖，無版權問題；低對比光點，中央留白。' }
  ];

  global.BG_IMAGES = BG_IMAGES;
  global.bgItem = function (id) {
    return BG_IMAGES.find(b => b.id === id) || BG_IMAGES[0];
  };
})(window);
