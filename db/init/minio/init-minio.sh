
      echo 'Esperando a que MinIO esté listo...';
      sleep 5;
      mc alias set myminio http://minio:9000 minioadmin minioadmin;
      mc mb myminio/mybucket --ignore-existing;
      mc policy set public myminio/mybucket || true;
      echo 'Bucket mybucket creado exitosamente';
      