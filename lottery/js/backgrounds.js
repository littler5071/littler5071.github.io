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
    { id: 'cny-white-blossom', label: '白花散景（Pixabay）', file: 'img/bg/cny-white-blossom.jpg', credit: 'Pixabay Content License（免標註）；白花綠葉柔焦散景，中央留白。' },
    { id: 'cny-white-cherry', label: '白櫻花枝（Pixabay）', file: 'img/bg/cny-white-cherry.jpg', credit: 'Pixabay Content License（免標註）；白花枝條柔焦，中央留白。' },
    { id: 'cny-linen', label: '米白亞麻紋（Pixabay）', file: 'img/bg/cny-linen.jpg', credit: 'Pixabay Content License（免標註）；細密織紋柔焦，中央留白。' },
    { id: 'cny-cotton', label: '奶油棉布紋（Pixabay）', file: 'img/bg/cny-cotton.jpg', credit: 'Pixabay Content License（免標註）；棉麻褶皺柔焦，中央留白。' }
  ];

  global.BG_IMAGES = BG_IMAGES;
  global.bgItem = function (id) {
    return BG_IMAGES.find(b => b.id === id) || BG_IMAGES[0];
  };
})(window);
