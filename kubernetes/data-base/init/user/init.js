const fs = require('fs');
db = db.getSiblingDB('Fragata_Users'); // Cambia esto por el nombre de tu base de datos
const CollectionsEmptyList = ['Messages_rabbitmq'];
/* crear colecciones vacias */
CollectionsEmptyList.forEach((collection) => {
  db.createCollection(collection);
});

console.log(
  `
  ------------------- Completado ---------------------
  Se creo DB Fragata_Courses
  Se crearon colecciones vacias ${CollectionsEmptyList.join(', ')}
  `
);