// The only place brand facts live. Everything here comes from the supplied deck / reference clip.
export const BRAND = {
  nameEn: 'JELLYFISH', subEn: 'ARCHITECTURAL LIGHTING', taglineEn: 'FACADE LIGHTING DESIGN',
  nameAr: 'جيلي فيش لإضاءة العمارة', taglineAr: 'حيث يبدأ الضوء، وتكتمل الحكاية',
  phone: '+966 56831 3692', site: 'jellyfish-lighting.com',
};
export const LUX = [
  {key: 'general', ar: 'المناطق العامة', range: [12, 27] as const, note: 'lx'},
  {key: 'wall', ar: 'الجدران والمشربيات', range: [55, 80] as const, note: 'lx'},
  {key: 'entrance', ar: 'المدخل', range: [200, 200] as const, note: 'lx'},
];
export const CUES = ['إضاءة أرضية', 'غسيل الجدران', 'النوافذ', 'الأقواس', 'المشربيات', 'المدخل'];
